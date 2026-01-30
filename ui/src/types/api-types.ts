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
// AGENT TYPES - Used for agent run requests and responses
// =============================================================================

export type AgentScenario = 'new_strategy' | 'existing_strategy';

export interface LLMRunConfig {
  model: string;
  temperature: number;
  responses?: string[] | null;
}

export interface AgentRunRequest {
  scenario?: AgentScenario;
  session_id?: string;
  investment_committee_instructions?: string | null;
  user_instructions?: string | null;
  trial_id?: string | null;
  llm_config: LLMRunConfig;
}

export interface AgentAcceptRequest {
  session_id: string;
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


export interface ExperimentsModel {
  id: string;
  strategy_name: string;
  num_trials: number;
  created_at: string;
  completed_at: string | null;
  status: string;
}

export interface TrialsModel {
  id: string;
  experiment_id: string;
  status: string;
  created_at: string;
  completed_at: string | null;
  num_iterations?: number; // Optional, future implementation from API
}

export interface TrialPerformanceModel {
  timestamp: number; // milliseconds since epoch
  roi: number;
  net_profit: number;
  portfolio_value: number;
}

export interface TrialOperationsModel {
  timestamp: number; // milliseconds since epoch
  total_filled_orders: number;
  total_completed_transfers: number;
  total_fees_paid: number;
  total_risk_management_pnl_guardrail_orders: number;
  total_risk_management_exposure_guardrail_orders: number;
  total_rebalancing_transfers: number;
}

export interface TrialLogsModel {
  logs: string;
}

export interface TrialTracebackModel {
  traceback: string;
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

export interface AgentSessionsModel {
  id: string;
  scenario: string;
  status: string;
  number_of_runs: number;
  current_code: string | null;
  previous_codes: string;
  previous_user_instructions: string;
  investment_committee_instructions: string | null;
  stack_trace: string | null;
  metrics: string | null;
  trial_id: string | null;
  created_at: string;
  updated_at: string;
}

export interface AgentRunResponse {
  session_id: string;
  run_number: number;
  code: string | null;
  status: string;
  error_message?: string | null;
}

export interface AgentAcceptResponse {
  status: string;
}

export interface RunAggregateMetrics {
  nodes_executed: number;
  llm_calls: number;
  input_tokens: number;
  output_tokens: number;
  total_tokens: number;
  code_validation_attempts: number;
}

export interface RunLLMCall {
  model?: string;
  input_tokens?: number;
  output_tokens?: number;
  total_tokens?: number;
  latency_seconds?: number;
  timestamp?: string;
  prompt_length?: number;
  response_length?: number;
  system_prompt?: string;
  user_prompt?: string;
  generated_code?: string;
  [key: string]: unknown;
}

export interface RunMetadataModel {
  run_number: number;
  started_at: string;
  completed_at: string | null;
  duration_seconds: number;
  aggregate_metrics: RunAggregateMetrics;
  llm_calls?: Array<RunLLMCall> | null;
  llm_config: LLMRunConfig;
}

export interface AgentSessionMetadataModel {
  session_id: string;
  total_runs: number;
  total_input_tokens: number;
  total_output_tokens: number;
  total_tokens: number;
  total_llm_calls: number;
  total_nodes_executed: number;
  total_duration_seconds: number;
  total_code_validation_attempts: number;
  runs: RunMetadataModel[];
}

export interface AgentLogsModel {
  logs: string;
}

// =============================================================================
// STRATEGY TYPES - Used for strategy browsing and details
// =============================================================================

export interface StrategiesModel {
  id: string;
  name: string;
  version: string;
  description: string;
  created_at: string;
  parameters: string;
}

export interface StrategyCodeModel {
  code: string;
}

// Used by experiment form and StrategyParameterInput (parsed from StrategiesModel.parameters JSON)
export interface StrategyParameter {
  name: string;
  param_type: string;
  description: string;
  default_value: string | number | boolean | null;
  required: boolean;
}
