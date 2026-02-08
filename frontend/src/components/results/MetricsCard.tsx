import type { PerformanceMetrics } from '../../types';

interface Props {
  strategy: PerformanceMetrics;
  benchmark: PerformanceMetrics;
}

interface MetricRow {
  label: string;
  stratVal: string;
  benchVal: string;
  highlight?: boolean;
  inverted?: boolean; // lower is better (drawdown, vol)
}

function fmt(n: number, suffix = '%'): string {
  return `${n >= 0 ? '' : ''}${n.toFixed(2)}${suffix}`;
}

export default function MetricsCard({ strategy, benchmark }: Props) {
  const s = strategy;
  const b = benchmark;

  const rows: MetricRow[] = [
    { label: 'CAGR', stratVal: fmt(s.cagr_pct), benchVal: fmt(b.cagr_pct), highlight: true },
    { label: 'Total Return', stratVal: fmt(s.total_return_pct), benchVal: fmt(b.total_return_pct) },
    { label: 'Volatility', stratVal: fmt(s.annualized_volatility_pct), benchVal: fmt(b.annualized_volatility_pct), inverted: true },
    { label: 'Max Drawdown', stratVal: fmt(s.max_drawdown_pct), benchVal: fmt(b.max_drawdown_pct), inverted: true },
    { label: 'Max DD Duration', stratVal: `${s.max_drawdown_duration_days}d`, benchVal: `${b.max_drawdown_duration_days}d`, inverted: true },
    { label: 'Sharpe Ratio', stratVal: s.sharpe_ratio.toFixed(2), benchVal: b.sharpe_ratio.toFixed(2), highlight: true },
    { label: 'Sortino Ratio', stratVal: s.sortino_ratio.toFixed(2), benchVal: b.sortino_ratio.toFixed(2) },
    { label: 'Calmar Ratio', stratVal: s.calmar_ratio.toFixed(2), benchVal: b.calmar_ratio.toFixed(2) },
    { label: 'Best Year', stratVal: fmt(s.best_year_pct), benchVal: fmt(b.best_year_pct) },
    { label: 'Worst Year', stratVal: fmt(s.worst_year_pct), benchVal: fmt(b.worst_year_pct), inverted: true },
  ];

  const relativeRows: { label: string; value: string }[] = [
    { label: 'Alpha', value: fmt(s.alpha_pct) },
    { label: 'Beta', value: s.beta.toFixed(3) },
    { label: 'Tracking Error', value: fmt(s.tracking_error_pct) },
    { label: 'Information Ratio', value: s.information_ratio.toFixed(2) },
  ];

  return (
    <div className="space-y-4">
      {/* Head-to-head */}
      <div className="border border-border rounded-xl overflow-hidden">
        <table className="w-full text-sm">
          <thead>
            <tr className="bg-surface-alt border-b border-border">
              <th className="text-left px-4 py-3 font-semibold text-text">Metric</th>
              <th className="text-right px-4 py-3 font-semibold text-primary">Strategy</th>
              <th className="text-right px-4 py-3 font-semibold text-bench">Benchmark</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r, i) => (
              <tr key={r.label} className={i % 2 === 0 ? 'bg-surface' : 'bg-surface-alt'}>
                <td className={`px-4 py-2.5 text-text ${r.highlight ? 'font-semibold' : ''}`}>
                  {r.label}
                </td>
                <td className="px-4 py-2.5 text-right font-mono tabular-nums">{r.stratVal}</td>
                <td className="px-4 py-2.5 text-right font-mono tabular-nums text-text-muted">{r.benchVal}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Relative metrics */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        {relativeRows.map((r) => (
          <div key={r.label} className="border border-border rounded-xl p-3 bg-surface text-center">
            <p className="text-xs text-text-muted mb-1">{r.label}</p>
            <p className="text-lg font-semibold font-mono tabular-nums text-text">{r.value}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
