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
  roi: number;
  net_profit: number;
  portfolio_value: number;
}

export interface Experiment {
  id: string;
  strategy_name: string;
  num_trials: number;
  created_at: number;
}

export interface Trial {
  id: string;
  experiment_id: string;
  status: string;
  created_at: number;
  completed_at: number | null;
}

// Component Props Types
export interface ExperimentListProps {
  experiments: Experiment[];
  trials: Record<string, Trial[]>;
  selectedTrial: Trial | null;
  onTrialSelect: (trial: Trial) => void;
}

export interface PerformanceControlsProps {
  experiments: Experiment[];
  trials: Record<string, Trial[]>;
  selectedExperiment: string;
  selectedTrial: string;
  onExperimentChange: (experiment: string) => void;
  onTrialChange: (trial: string) => void;
  onRefresh: () => void;
  isLoading: boolean;
}

export interface PerformanceChartProps {
  data: PerformanceData[];
  title?: string;
}

export interface OHLCVControlsProps {
  availableExchanges: string[];
  availablePairs: Record<string, string[]>;
  selectedExchange: string;
  selectedPair: string;
  startTimestamp: string;
  endTimestamp: string;
  onExchangeChange: (exchange: string) => void;
  onPairChange: (pair: string) => void;
  onStartTimestampChange: (timestamp: string) => void;
  onEndTimestampChange: (timestamp: string) => void;
  onRefresh: () => void;
  isLoading: boolean;
}

export interface OHLCVChartProps {
  data: OHLCVData[];
  title?: string;
} 