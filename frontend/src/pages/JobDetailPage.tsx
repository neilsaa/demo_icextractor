import { useParams, Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { Download, ArrowLeft, Loader2 } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { getJob, getDownloadUrl } from "@/services/api";

const PIN_COLUMNS = [
  { key: "pin_number", label: "Pin #" },
  { key: "pin_name", label: "Pin Name" },
  { key: "terminal_type", label: "Terminal Type" },
  { key: "direction", label: "Direction" },
  { key: "abs_rating_min", label: "Abs Min" },
  { key: "abs_rating_max", label: "Abs Max" },
  { key: "supply_voltage_min", label: "Vcc Min" },
  { key: "supply_voltage_typ", label: "Vcc Typ" },
  { key: "supply_voltage_max", label: "Vcc Max" },
  { key: "signal_voltage_min", label: "Sig Min" },
  { key: "signal_voltage_typ", label: "Sig Typ" },
  { key: "signal_voltage_max", label: "Sig Max" },
  { key: "termination_type", label: "Term Type" },
  { key: "connected_filter_type", label: "Filter" },
  { key: "termination_end_pin_name", label: "Term End" },
] as const;

export default function JobDetailPage() {
  const { id } = useParams<{ id: string }>();
  const { data: job, isLoading } = useQuery({
    queryKey: ["job", id],
    queryFn: () => getJob(id!),
    refetchInterval: (query) => {
      const status = query.state.data?.status;
      return status === "pending" || status === "processing" ? 2000 : false;
    },
  });

  if (isLoading) {
    return (
      <div className="flex justify-center py-12">
        <Loader2 className="h-8 w-8 animate-spin text-muted-foreground" />
      </div>
    );
  }

  if (!job) {
    return <p className="text-center text-destructive py-12">Job not found</p>;
  }

  const pins = job.result_data?.pins ?? [];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <Button variant="ghost" size="sm" asChild>
            <Link to="/jobs"><ArrowLeft className="h-4 w-4 mr-1" /> Back</Link>
          </Button>
          <h2 className="text-xl font-semibold">{job.filename}</h2>
          <Badge variant={job.status === "completed" ? "default" : job.status === "failed" ? "destructive" : "secondary"}>
            {job.status}
          </Badge>
        </div>

        {job.status === "completed" && (
          <Button asChild>
            <a href={getDownloadUrl(job.id)} download>
              <Download className="mr-2 h-4 w-4" /> Download Excel
            </a>
          </Button>
        )}
      </div>

      {(job.status === "pending" || job.status === "processing") && (
        <Card>
          <CardContent className="flex items-center justify-center py-12">
            <Loader2 className="h-6 w-6 animate-spin mr-3" />
            <span className="text-muted-foreground">
              {job.status === "pending" ? "Waiting to process..." : "Extracting pin data..."}
            </span>
          </CardContent>
        </Card>
      )}

      {job.status === "failed" && job.error && (
        <Card className="border-destructive">
          <CardHeader>
            <CardTitle className="text-destructive">Error</CardTitle>
          </CardHeader>
          <CardContent>
            <pre className="text-sm whitespace-pre-wrap">{job.error}</pre>
          </CardContent>
        </Card>
      )}

      {job.status === "completed" && pins.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>
              {job.result_data?.component_name ?? "Extracted Pin Data"} — {pins.length} pins
            </CardTitle>
          </CardHeader>
          <CardContent className="overflow-x-auto">
            <Table>
              <TableHeader>
                <TableRow>
                  {PIN_COLUMNS.map((col) => (
                    <TableHead key={col.key} className="whitespace-nowrap text-xs">
                      {col.label}
                    </TableHead>
                  ))}
                </TableRow>
              </TableHeader>
              <TableBody>
                {pins.map((pin, i) => (
                  <TableRow key={i}>
                    {PIN_COLUMNS.map((col) => (
                      <TableCell key={col.key} className="text-sm">
                        {(pin as Record<string, string | null>)[col.key] ?? "—"}
                      </TableCell>
                    ))}
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
