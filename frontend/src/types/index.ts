// ---- Enums ----

export type AssetClass = 'equity' | 'fixed_income' | 'commodity' | 'alternative' | 'cash';
export type SleeveType = 'core' | 'satellite';
export type RebalanceFrequency = 'monthly' | 'quarterly' | 'semiannual' | 'annual';
export type RuleOperator = 'gt' | 'lt' | 'gte' | 'lte';
export type RuleMetric =
  | 'momentum_1m' | 'momentum_3m' | 'momentum_6m' | 'momentum_12m'
  | 'rel_momentum_3m' | 'rel_momentum_6m'
  | 'price_vs_sma200'
  | 'volatility_60d'
  | 'drawdown';
export type RuleActionType = 'reduce_weight' | 'increase_weight' | 'replace_with' | 'set_weight';

// ---- Portfolio ----

export interface Holding {
  ticker: string;
  weight: number;
  asset_class: AssetClass;
  sleeve: SleeveType;
}

export interface PortfolioSpec {
  name: string;
  core_weight: number;
  holdings: Holding[];
}

export interface BenchmarkSpec {
  name: string;
  holdings: Holding[];
}

// ---- Rules ----

export interface RuleAction {
  action_type: RuleActionType;
  target_ticker: string;
  value: number;
  replacement_ticker?: string | null;
}

export interface RebalanceRule {
  name: string;
  description: string;
  metric: RuleMetric;
  ticker: string;
  operator: RuleOperator;
  threshold: number;
  actions: RuleAction[];
  priority: number;
}

export interface RebalanceConfig {
  frequency: RebalanceFrequency;
  rules: RebalanceRule[];
  drift_rebalance: boolean;
  max_drift_pct: number;
}

// ---- Backtest ----

export interface BacktestRequest {
  portfolio: PortfolioSpec;
  benchmark: BenchmarkSpec;
  rebalance_config: RebalanceConfig;
  start_date: string; // YYYY-MM-DD
  end_date: string;
  initial_capital: number;
}

export interface PerformanceMetrics {
  total_return_pct: number;
  cagr_pct: number;
  best_year_pct: number;
  worst_year_pct: number;
  annualized_volatility_pct: number;
  max_drawdown_pct: number;
  max_drawdown_duration_days: number;
  sharpe_ratio: number;
  sortino_ratio: number;
  calmar_ratio: number;
  alpha_pct: number;
  beta: number;
  tracking_error_pct: number;
  information_ratio: number;
}

export interface TimeSeriesPoint {
  date: string;
  value: number;
}

export interface RebalanceEvent {
  date: string;
  rule_name: string | null;
  old_weights: Record<string, number>;
  new_weights: Record<string, number>;
  trades: Record<string, number>;
}

export interface BacktestResult {
  id: string | null;
  created_at: string | null;
  request: BacktestRequest;
  strategy_metrics: PerformanceMetrics;
  benchmark_metrics: PerformanceMetrics;
  strategy_equity_curve: TimeSeriesPoint[];
  benchmark_equity_curve: TimeSeriesPoint[];
  strategy_drawdown_series: TimeSeriesPoint[];
  rolling_12m_return: TimeSeriesPoint[];
  annual_returns: Record<string, number>;
  benchmark_annual_returns: Record<string, number>;
  rebalance_events: RebalanceEvent[];
}

// ---- UI helpers ----

export const METRIC_LABELS: Record<RuleMetric, string> = {
  momentum_1m: '1-Month Momentum',
  momentum_3m: '3-Month Momentum',
  momentum_6m: '6-Month Momentum',
  momentum_12m: '12-Month Momentum',
  rel_momentum_3m: '3-Month Relative Momentum',
  rel_momentum_6m: '6-Month Relative Momentum',
  price_vs_sma200: 'Price vs 200-Day SMA',
  volatility_60d: '60-Day Volatility',
  drawdown: 'Current Drawdown',
};

export const OPERATOR_LABELS: Record<RuleOperator, string> = {
  gt: 'is above',
  lt: 'is below',
  gte: 'is at or above',
  lte: 'is at or below',
};

export const ACTION_LABELS: Record<RuleActionType, string> = {
  reduce_weight: 'Reduce weight by',
  increase_weight: 'Increase weight by',
  replace_with: 'Replace with',
  set_weight: 'Set weight to',
};

export const FREQUENCY_LABELS: Record<RebalanceFrequency, string> = {
  monthly: 'Monthly',
  quarterly: 'Quarterly',
  semiannual: 'Semi-Annual',
  annual: 'Annual',
};

export const ASSET_CLASS_LABELS: Record<AssetClass, string> = {
  equity: 'Equity',
  fixed_income: 'Fixed Income',
  commodity: 'Commodity',
  alternative: 'Alternative',
  cash: 'Cash',
};
