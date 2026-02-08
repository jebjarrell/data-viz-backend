import { useState } from 'react';
import { Play, Loader2 } from 'lucide-react';
import type {
  BacktestRequest,
  BacktestResult,
  BenchmarkSpec,
  PortfolioSpec,
  RebalanceConfig,
} from '../types';
import { runBacktest } from '../api/client';
import PortfolioBuilder from '../components/portfolio/PortfolioBuilder';
import RulesBuilder from '../components/rules/RulesBuilder';
import BacktestConfig from '../components/shared/BacktestConfig';
import ResultsDashboard from '../components/results/ResultsDashboard';

const DEFAULT_PORTFOLIO: PortfolioSpec = {
  name: 'Endowment Strategy',
  core_weight: 0.70,
  holdings: [
    { ticker: 'SPY', weight: 0.40, asset_class: 'equity', sleeve: 'core' },
    { ticker: 'AGG', weight: 0.30, asset_class: 'fixed_income', sleeve: 'core' },
    { ticker: 'VNQ', weight: 0.15, asset_class: 'alternative', sleeve: 'core' },
    { ticker: 'TIP', weight: 0.15, asset_class: 'fixed_income', sleeve: 'core' },
    { ticker: 'XLK', weight: 0.40, asset_class: 'equity', sleeve: 'satellite' },
    { ticker: 'XLE', weight: 0.30, asset_class: 'equity', sleeve: 'satellite' },
    { ticker: 'SLV', weight: 0.15, asset_class: 'commodity', sleeve: 'satellite' },
    { ticker: 'SHV', weight: 0.15, asset_class: 'cash', sleeve: 'satellite' },
  ],
};

const DEFAULT_BENCHMARK: BenchmarkSpec = {
  name: '60/40 Benchmark',
  holdings: [
    { ticker: 'SPY', weight: 0.60, asset_class: 'equity', sleeve: 'core' },
    { ticker: 'AGG', weight: 0.40, asset_class: 'fixed_income', sleeve: 'core' },
  ],
};

const DEFAULT_REBALANCE: RebalanceConfig = {
  frequency: 'quarterly',
  rules: [],
  drift_rebalance: true,
  max_drift_pct: 0.05,
};

type Tab = 'portfolio' | 'rules' | 'results';

export default function BacktestPage() {
  const [portfolio, setPortfolio] = useState<PortfolioSpec>(DEFAULT_PORTFOLIO);
  const [benchmark, setBenchmark] = useState<BenchmarkSpec>(DEFAULT_BENCHMARK);
  const [rebalanceConfig, setRebalanceConfig] = useState<RebalanceConfig>(DEFAULT_REBALANCE);
  const [startDate, setStartDate] = useState('2005-01-01');
  const [endDate, setEndDate] = useState('2024-12-31');
  const [initialCapital, setInitialCapital] = useState(1_000_000);
  const [result, setResult] = useState<BacktestResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [tab, setTab] = useState<Tab>('portfolio');

  const handleRun = async () => {
    setLoading(true);
    setError(null);
    try {
      const request: BacktestRequest = {
        portfolio,
        benchmark,
        rebalance_config: rebalanceConfig,
        start_date: startDate,
        end_date: endDate,
        initial_capital: initialCapital,
      };
      const res = await runBacktest(request);
      setResult(res);
      setTab('results');
    } catch (e: any) {
      setError(e.message || 'Backtest failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-surface-alt">
      {/* Header */}
      <header className="bg-surface border-b border-border sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center gap-3">
              <div className="w-8 h-8 rounded-lg bg-primary flex items-center justify-center">
                <span className="text-white font-bold text-sm">BT</span>
              </div>
              <h1 className="text-lg font-bold text-text">Portfolio BackTester</h1>
            </div>
            <button
              onClick={handleRun}
              disabled={loading}
              className="flex items-center gap-2 px-5 py-2.5 text-sm font-semibold bg-primary text-white rounded-lg hover:bg-primary-dark transition-colors disabled:opacity-60 disabled:cursor-not-allowed"
            >
              {loading ? (
                <>
                  <Loader2 size={16} className="animate-spin" /> Running...
                </>
              ) : (
                <>
                  <Play size={16} /> Run Backtest
                </>
              )}
            </button>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        {/* Error banner */}
        {error && (
          <div className="mb-4 px-4 py-3 rounded-lg bg-danger/10 border border-danger/20 text-danger text-sm">
            {error}
          </div>
        )}

        {/* Tabs */}
        <div className="flex gap-1 mb-6 bg-surface rounded-xl p-1 border border-border w-fit">
          {([
            ['portfolio', 'Portfolio'],
            ['rules', 'Rules'],
            ['results', 'Results'],
          ] as [Tab, string][]).map(([key, label]) => (
            <button
              key={key}
              onClick={() => setTab(key)}
              className={`px-5 py-2 text-sm font-medium rounded-lg transition-colors ${
                tab === key
                  ? 'bg-primary text-white'
                  : 'text-text-muted hover:text-text hover:bg-surface-alt'
              } ${key === 'results' && !result ? 'opacity-40 cursor-not-allowed' : ''}`}
              disabled={key === 'results' && !result}
            >
              {label}
            </button>
          ))}
        </div>

        {/* Tab content */}
        {tab === 'portfolio' && (
          <div className="space-y-6">
            <BacktestConfig
              startDate={startDate}
              endDate={endDate}
              initialCapital={initialCapital}
              onStartDateChange={setStartDate}
              onEndDateChange={setEndDate}
              onCapitalChange={setInitialCapital}
            />
            <PortfolioBuilder
              portfolio={portfolio}
              benchmark={benchmark}
              onPortfolioChange={setPortfolio}
              onBenchmarkChange={setBenchmark}
            />
          </div>
        )}

        {tab === 'rules' && (
          <RulesBuilder config={rebalanceConfig} onChange={setRebalanceConfig} />
        )}

        {tab === 'results' && result && (
          <ResultsDashboard result={result} />
        )}
      </div>
    </div>
  );
}
