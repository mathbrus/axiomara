export interface OHLCVAvailability {
  exchanges: string[];
  pairs_by_exchange: Record<string, string[]>;
}

export interface PerformanceAvailability {
  strategies: string[];
  experiments_by_strategy: Record<string, string[]>;
  trials_by_experiment: Record<string, string[]>;
}

export type ViewType = 'ohlcv' | 'performance';

export interface OHLCVParams {
  exchange: string;
  pair: string;
  start: number;
  end: number;
}

export interface PerformanceParams {
  strategy_name: string;
  experiment_id: string;
  trial_id: string;
}

export interface OHLCVData {
  timestamp: number;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

export interface PerformanceData {
  timestamp: number;
  value: number;
  metadata?: Record<string, any>;
} 