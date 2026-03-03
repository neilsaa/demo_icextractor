export interface PinData {
  pin_number: string | null;
  pin_name: string | null;
  terminal_type: string | null;
  direction: string | null;
  abs_rating_min: string | null;
  abs_rating_max: string | null;
  supply_voltage_min: string | null;
  supply_voltage_typ: string | null;
  supply_voltage_max: string | null;
  signal_voltage_min: string | null;
  signal_voltage_typ: string | null;
  signal_voltage_max: string | null;
  termination_type: string | null;
  connected_filter_type: string | null;
  termination_end_pin_name: string | null;
}

export interface ExtractionResult {
  component_name: string | null;
  pins: PinData[];
}

export interface Job {
  id: string;
  filename: string;
  status: string;
  result_data: ExtractionResult | null;
  error: string | null;
  created_at: string;
  updated_at: string;
}

export interface JobListItem {
  id: string;
  filename: string;
  status: string;
  created_at: string;
  updated_at: string;
}
