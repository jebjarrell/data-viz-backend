interface Props {
  startDate: string;
  endDate: string;
  initialCapital: number;
  onStartDateChange: (d: string) => void;
  onEndDateChange: (d: string) => void;
  onCapitalChange: (c: number) => void;
}

export default function BacktestConfig({
  startDate,
  endDate,
  initialCapital,
  onStartDateChange,
  onEndDateChange,
  onCapitalChange,
}: Props) {
  return (
    <div className="grid gap-4 sm:grid-cols-3">
      <div>
        <label className="block text-sm font-medium text-text mb-1.5">Start Date</label>
        <input
          type="date"
          value={startDate}
          onChange={(e) => onStartDateChange(e.target.value)}
          className="w-full px-4 py-2.5 border border-border rounded-lg bg-surface focus:outline-none focus:ring-2 focus:ring-primary/30"
        />
      </div>
      <div>
        <label className="block text-sm font-medium text-text mb-1.5">End Date</label>
        <input
          type="date"
          value={endDate}
          onChange={(e) => onEndDateChange(e.target.value)}
          className="w-full px-4 py-2.5 border border-border rounded-lg bg-surface focus:outline-none focus:ring-2 focus:ring-primary/30"
        />
      </div>
      <div>
        <label className="block text-sm font-medium text-text mb-1.5">Initial Capital</label>
        <div className="relative">
          <span className="absolute left-3 top-1/2 -translate-y-1/2 text-text-muted">$</span>
          <input
            type="text"
            value={initialCapital.toLocaleString()}
            onChange={(e) => {
              const raw = e.target.value.replace(/[^0-9]/g, '');
              if (raw) onCapitalChange(Number(raw));
            }}
            className="w-full pl-7 pr-4 py-2.5 border border-border rounded-lg bg-surface focus:outline-none focus:ring-2 focus:ring-primary/30 tabular-nums"
          />
        </div>
      </div>
    </div>
  );
}
