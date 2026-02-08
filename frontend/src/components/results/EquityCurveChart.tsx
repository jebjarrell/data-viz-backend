import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  Legend,
  CartesianGrid,
} from 'recharts';
import type { TimeSeriesPoint } from '../../types';

interface Props {
  strategy: TimeSeriesPoint[];
  benchmark: TimeSeriesPoint[];
}

export default function EquityCurveChart({ strategy, benchmark }: Props) {
  // Merge into a single array keyed by date
  const benchMap = new Map(benchmark.map((p) => [p.date, p.value]));
  const data = strategy.map((p) => ({
    date: p.date,
    strategy: p.value,
    benchmark: benchMap.get(p.date) ?? null,
  }));

  // Show only every Nth label to avoid clutter
  const tickInterval = Math.max(1, Math.floor(data.length / 8));

  const formatCurrency = (v: number) =>
    `$${(v / 1_000_000).toFixed(2)}M`;

  return (
    <div className="border border-border rounded-xl p-5 bg-surface">
      <h3 className="font-semibold text-text mb-4">Equity Curve</h3>
      <ResponsiveContainer width="100%" height={360}>
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
          <XAxis
            dataKey="date"
            tickFormatter={(d: string) => d.slice(0, 7)}
            interval={tickInterval}
            tick={{ fontSize: 11 }}
            stroke="#94a3b8"
          />
          <YAxis
            tickFormatter={formatCurrency}
            tick={{ fontSize: 11 }}
            stroke="#94a3b8"
            width={80}
          />
          <Tooltip
            labelFormatter={(d) => String(d)}
            formatter={(v, name) => [
              `$${Number(v).toLocaleString(undefined, { maximumFractionDigits: 0 })}`,
              String(name).charAt(0).toUpperCase() + String(name).slice(1),
            ]}
            contentStyle={{ fontSize: 12, borderRadius: 8, border: '1px solid #e2e8f0' }}
          />
          <Legend />
          <Line
            type="monotone"
            dataKey="strategy"
            stroke="#2563eb"
            strokeWidth={2}
            dot={false}
            name="Strategy"
          />
          <Line
            type="monotone"
            dataKey="benchmark"
            stroke="#94a3b8"
            strokeWidth={2}
            dot={false}
            name="Benchmark"
            strokeDasharray="6 3"
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
