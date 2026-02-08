import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  Legend,
  CartesianGrid,
  Cell,
} from 'recharts';

interface Props {
  strategyReturns: Record<string, number>;
  benchmarkReturns: Record<string, number>;
}

export default function AnnualReturnsChart({ strategyReturns, benchmarkReturns }: Props) {
  const allYears = Array.from(
    new Set([...Object.keys(strategyReturns), ...Object.keys(benchmarkReturns)])
  ).sort();

  const data = allYears.map((year) => ({
    year,
    strategy: strategyReturns[year] ?? 0,
    benchmark: benchmarkReturns[year] ?? 0,
  }));

  return (
    <div className="border border-border rounded-xl p-5 bg-surface">
      <h3 className="font-semibold text-text mb-4">Annual Returns</h3>
      <ResponsiveContainer width="100%" height={280}>
        <BarChart data={data} barGap={2}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" vertical={false} />
          <XAxis dataKey="year" tick={{ fontSize: 11 }} stroke="#94a3b8" />
          <YAxis
            tickFormatter={(v: number) => `${v}%`}
            tick={{ fontSize: 11 }}
            stroke="#94a3b8"
            width={50}
          />
          <Tooltip
            formatter={(v, name) => [
              `${Number(v).toFixed(2)}%`,
              String(name).charAt(0).toUpperCase() + String(name).slice(1),
            ]}
            contentStyle={{ fontSize: 12, borderRadius: 8, border: '1px solid #e2e8f0' }}
          />
          <Legend />
          <Bar dataKey="strategy" name="Strategy" radius={[3, 3, 0, 0]}>
            {data.map((entry, i) => (
              <Cell
                key={i}
                fill={entry.strategy >= 0 ? '#2563eb' : '#ef4444'}
              />
            ))}
          </Bar>
          <Bar dataKey="benchmark" name="Benchmark" fill="#cbd5e1" radius={[3, 3, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
