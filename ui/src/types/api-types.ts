// =============================================================================
// REQUEST TYPES - Used for API requests and form submissions
// =============================================================================

export interface OHLCVRequest {
  exchange: string;
  pair: string;
  start: number;
  end: number;
}

export interface OHLCVTimeRangeRequest {
  exchange: string;
  pair: string;
}

export interface PerformanceRequest {
  trial_id: string;
}

export interface TrialsRequest {
  experiment_id: string;
}

// =============================================================================
// CONFIGURATION TYPES - Used for experiment setup and execution
// =============================================================================

export interface StrategyConfig {
  name: string;
  parameters: Record<string, string | number | boolean | (string | number)[]>;
}

export interface InitialInvestmentConfig {
  USDT: number;
  BTC: number;
  ETH: number;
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

export interface OHLCVModel {
  timestamp: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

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

export interface OHLCVAvailability {
  exchanges: string[];
  pairs_by_exchange: Record<string, string[]>;
}

export interface OHLCVTimeRange {
  min_timestamp: number;
  max_timestamp: number;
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
