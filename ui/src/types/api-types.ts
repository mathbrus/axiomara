// =============================================================================
// REQUEST TYPES - Used for API requests and form submissions
// =============================================================================

export interface PerformanceRequest {
  trial_id: string;
}

export interface TrialsRequest {
  experiment_id: string;
}

export interface CreateMarketDataObjectRequest {
  exchange: string;
  pair: string;
  since: string;
  until: string;
  candle_interval: string;
}

// =============================================================================
// CONFIGURATION TYPES - Used for experiment setup and execution
// =============================================================================

export interface StrategyConfig {
  name: string;
  parameters: Record<string, (string | number | boolean)[]>;
}

export interface InitialInvestmentConfig {
  [asset: string]: number;
}

export interface TradingConfig {
  exchanges: string[];
  pairs: string[];
  initial_investment: Record<string, InitialInvestmentConfig>;
}

export interface TimeConfig {
  start: string;
  end: string;
  candle_interval: string;
  backtesting_cycle_window: number;
}

export interface SystemConfig {
  max_backtesting_cycles: number;
}

export interface DataConfig {
  data_consistency_margin: number;
}

export interface ExperimentConfig {
  experiment: Record<string, string | number>;
  strategy: StrategyConfig;
  trading: TradingConfig;
  time: TimeConfig;
  system: SystemConfig;
  data: DataConfig;
}

// =============================================================================
// RESPONSE TYPES - Used for API responses and data display
// =============================================================================

export interface PerformanceModel {
  timestamp: string;
  roi: number;
  net_profit: number;
  portfolio_value: number;
}

export interface ExperimentsModel {
  id: string;
  strategy_name: string;
  num_trials: number;
  created_at: string;
}

export interface TrialsModel {
  id: string;
  experiment_id: string;
  status: string;
  created_at: string;
  completed_at: string | null;
}

export interface MasterMarketDataModel {
  id: string;
  table_id: string;
  exchange: string;
  pair: string;
  candle_interval: string;
  since: string;
  until: string;
  market_data_type: string;
  status: string;
  created_at: string;
  rows_count_theoretical: number | null;
  is_consistent: boolean | null;
}

export interface MarketDataObjectModel {
  timestamp: number; // milliseconds since epoch
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

// =============================================================================
// STRATEGY TYPES - Used for strategy discovery and metadata
// =============================================================================

export type StrategyName = string;

export interface StrategyParameter {
  name: string;
  param_type: string;
  description: string;
  default_value: string | number | boolean | null;
  required: boolean;
}

export interface StrategyMetadata {
  name: StrategyName;
  parameters: StrategyParameter[];
}
