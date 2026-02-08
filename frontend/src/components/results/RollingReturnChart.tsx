import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  ReferenceLine,
} from 'recharts';
import type { TimeSeriesPoint } from '../../types';

interface Props {
  data: TimeSeriesPoint[];
}

export default function RollingReturnChart({ data }: Props) {
  const tickInterval = Math.max(1, Math.floor(data.length / 8));

  return (
    <div className="border border-border rounded-xl p-5 bg-surface">
      <h3 className="font-semibold text-text mb-4">Rolling 12-Month Return</h3>
      <ResponsiveContainer width="100%" height={240}>
        <AreaChart data={data}>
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
            formatter={(v) => [`${Number(v).toFixed(2)}%`, 'Rolling 12m']}
            contentStyle={{ fontSize: 12, borderRadius: 8, border: '1px solid #e2e8f0' }}
          />
          <ReferenceLine y={0} stroke="#94a3b8" strokeDasharray="3 3" />
          <Area
            type="monotone"
            dataKey="value"
            stroke="#2563eb"
            fill="#2563eb"
            fillOpacity={0.1}
            strokeWidth={1.5}
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}
