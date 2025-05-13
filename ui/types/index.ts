export interface OHLCVData {
  timestamp: number;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

export interface OHLCVAvailability {
  exchanges: string[];
  pairs_by_exchange: Record<string, string[]>;
}

export interface OHLCVTimeRange {
  min_timestamp: number;
  max_timestamp: number;
}

export interface Experiment {
  id: string;
  name: string;
  description: string;
  created_at: string;
  status: string;
}

export interface Trial {
  id: string;
  experiment_id: string;
  status: string;
  created_at: string;
  parameters: Record<string, any>;
}

export interface ApiError {
  message: string;
  status?: number;
} 