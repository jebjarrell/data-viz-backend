import { Download } from 'lucide-react';
import type { BacktestResult } from '../../types';
import { downloadCsv } from '../../api/client';
import MetricsCard from './MetricsCard';
import EquityCurveChart from './EquityCurveChart';
import DrawdownChart from './DrawdownChart';
import AnnualReturnsChart from './AnnualReturnsChart';
import RollingReturnChart from './RollingReturnChart';
import RebalanceLog from './RebalanceLog';

interface Props {
  result: BacktestResult;
}

export default function ResultsDashboard({ result }: Props) {
  const finalStratValue = result.strategy_equity_curve[result.strategy_equity_curve.length - 1]?.value ?? 0;
  const finalBenchValue = result.benchmark_equity_curve[result.benchmark_equity_curve.length - 1]?.value ?? 0;
  const capital = result.request.initial_capital;

  return (
    <div className="space-y-6">
      {/* Header bar */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-text">{result.request.portfolio.name}</h2>
          <p className="text-sm text-text-muted">
            {result.request.start_date} to {result.request.end_date}
            &nbsp;&middot;&nbsp;
            ${capital.toLocaleString()} initial capital
          </p>
        </div>
        <button
          onClick={() => downloadCsv(result)}
          className="flex items-center gap-2 px-4 py-2 text-sm font-medium bg-primary text-white rounded-lg hover:bg-primary-dark transition-colors"
        >
          <Download size={16} /> Export CSV
        </button>
      </div>

      {/* Big numbers */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        <BigNumber
          label="Final Value (Strategy)"
          value={`$${finalStratValue.toLocaleString(undefined, { maximumFractionDigits: 0 })}`}
          color="text-primary"
        />
        <BigNumber
          label="Final Value (Benchmark)"
          value={`$${finalBenchValue.toLocaleString(undefined, { maximumFractionDigits: 0 })}`}
          color="text-bench"
        />
        <BigNumber
          label="Strategy CAGR"
          value={`${result.strategy_metrics.cagr_pct.toFixed(2)}%`}
          color={result.strategy_metrics.cagr_pct >= 0 ? 'text-positive' : 'text-negative'}
        />
        <BigNumber
          label="Max Drawdown"
          value={`${result.strategy_metrics.max_drawdown_pct.toFixed(2)}%`}
          color="text-negative"
        />
      </div>

      {/* Charts */}
      <EquityCurveChart
        strategy={result.strategy_equity_curve}
        benchmark={result.benchmark_equity_curve}
      />

      <div className="grid gap-6 lg:grid-cols-2">
        <DrawdownChart drawdown={result.strategy_drawdown_series} />
        <RollingReturnChart data={result.rolling_12m_return} />
      </div>

      <AnnualReturnsChart
        strategyReturns={result.annual_returns}
        benchmarkReturns={result.benchmark_annual_returns}
      />

      {/* Metrics table */}
      <MetricsCard
        strategy={result.strategy_metrics}
        benchmark={result.benchmark_metrics}
      />

      {/* Rebalance log */}
      <RebalanceLog events={result.rebalance_events} />
    </div>
  );
}

function BigNumber({ label, value, color }: { label: string; value: string; color: string }) {
  return (
    <div className="border border-border rounded-xl p-4 bg-surface">
      <p className="text-xs text-text-muted mb-1">{label}</p>
      <p className={`text-2xl font-bold font-mono tabular-nums ${color}`}>{value}</p>
    </div>
  );
}
