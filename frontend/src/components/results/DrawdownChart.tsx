import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from 'recharts';
import type { TimeSeriesPoint } from '../../types';

interface Props {
  drawdown: TimeSeriesPoint[];
}

export default function DrawdownChart({ drawdown }: Props) {
  const tickInterval = Math.max(1, Math.floor(drawdown.length / 8));

  return (
    <div className="border border-border rounded-xl p-5 bg-surface">
      <h3 className="font-semibold text-text mb-4">Drawdown</h3>
      <ResponsiveContainer width="100%" height={240}>
        <AreaChart data={drawdown}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
          <XAxis
            dataKey="date"
            tickFormatter={(d: string) => d.slice(0, 7)}
            interval={tickInterval}
            tick={{ fontSize: 11 }}
            stroke="#94a3b8"
          />
          <YAxis
            tickFormatter={(v: number) => `${v.toFixed(0)}%`}
            tick={{ fontSize: 11 }}
            stroke="#94a3b8"
            width={50}
          />
          <Tooltip
            labelFormatter={(d) => String(d)}
            formatter={(v) => [`${Number(v).toFixed(2)}%`, 'Drawdown']}
            contentStyle={{ fontSize: 12, borderRadius: 8, border: '1px solid #e2e8f0' }}
          />
          <Area
            type="monotone"
            dataKey="value"
            stroke="#ef4444"
            fill="#ef4444"
            fillOpacity={0.15}
            strokeWidth={1.5}
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}
