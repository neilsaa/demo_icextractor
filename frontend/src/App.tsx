import { BrowserRouter, Routes, Route, Link, useLocation } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { Upload, List } from "lucide-react";
import { Button } from "@/components/ui/button";
import UploadPage from "@/pages/UploadPage";
import JobsPage from "@/pages/JobsPage";
import JobDetailPage from "@/pages/JobDetailPage";

const queryClient = new QueryClient();

function Nav() {
  const location = useLocation();
  return (
    <header className="border-b bg-background">
      <div className="max-w-6xl mx-auto px-4 h-14 flex items-center justify-between">
        <Link to="/" className="text-lg font-semibold tracking-tight">
          IC Extractor
        </Link>
        <nav className="flex gap-1">
          <Button
            variant={location.pathname === "/" ? "secondary" : "ghost"}
            size="sm"
            asChild
          >
            <Link to="/"><Upload className="mr-1 h-4 w-4" /> Upload</Link>
          </Button>
          <Button
            variant={location.pathname.startsWith("/jobs") ? "secondary" : "ghost"}
            size="sm"
            asChild
          >
            <Link to="/jobs"><List className="mr-1 h-4 w-4" /> Jobs</Link>
          </Button>
        </nav>
      </div>
    </header>
  );
}

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <div className="min-h-screen bg-background text-foreground">
          <Nav />
          <main className="max-w-6xl mx-auto px-4 py-8">
            <Routes>
              <Route path="/" element={<UploadPage />} />
              <Route path="/jobs" element={<JobsPage />} />
              <Route path="/jobs/:id" element={<JobDetailPage />} />
            </Routes>
          </main>
        </div>
      </BrowserRouter>
    </QueryClientProvider>
  );
}
