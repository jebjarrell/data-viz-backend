import type { BenchmarkSpec, PortfolioSpec } from '../../types';
import SleevePanel from './SleevePanel';
import HoldingRow from './HoldingRow';
import { Plus } from 'lucide-react';

interface Props {
  portfolio: PortfolioSpec;
  benchmark: BenchmarkSpec;
  onPortfolioChange: (p: PortfolioSpec) => void;
  onBenchmarkChange: (b: BenchmarkSpec) => void;
}

export default function PortfolioBuilder({
  portfolio,
  benchmark,
  onPortfolioChange,
  onBenchmarkChange,
}: Props) {
  const corePct = Math.round(portfolio.core_weight * 100);
  const satPct = 100 - corePct;

  return (
    <div className="space-y-6">
      {/* Portfolio Name */}
      <div>
        <label className="block text-sm font-medium text-text mb-1.5">Portfolio Name</label>
        <input
          type="text"
          value={portfolio.name}
          onChange={(e) => onPortfolioChange({ ...portfolio, name: e.target.value })}
          className="w-full px-4 py-2.5 border border-border rounded-lg bg-surface focus:outline-none focus:ring-2 focus:ring-primary/30"
          placeholder="My Endowment Strategy"
        />
      </div>

      {/* Core / Satellite Split */}
      <div>
        <label className="block text-sm font-medium text-text mb-1.5">
          Core / Satellite Split
        </label>
        <div className="flex items-center gap-4">
          <span className="text-sm font-medium text-primary w-20">Core {corePct}%</span>
          <input
            type="range"
            min={10}
            max={90}
            step={5}
            value={corePct}
            onChange={(e) =>
              onPortfolioChange({ ...portfolio, core_weight: Number(e.target.value) / 100 })
            }
            className="flex-1 accent-primary"
          />
          <span className="text-sm font-medium text-accent w-24 text-right">Satellite {satPct}%</span>
        </div>
        {/* Visual bar */}
        <div className="mt-2 h-3 rounded-full overflow-hidden flex">
          <div className="bg-primary" style={{ width: `${corePct}%` }} />
          <div className="bg-accent" style={{ width: `${satPct}%` }} />
        </div>
      </div>

      {/* Sleeves */}
      <div className="grid gap-6 lg:grid-cols-2">
        <SleevePanel
          title="Core Holdings"
          sleeve="core"
          allocationPct={corePct}
          holdings={portfolio.holdings}
          onChange={(holdings) => onPortfolioChange({ ...portfolio, holdings })}
        />
        <SleevePanel
          title="Satellite Holdings"
          sleeve="satellite"
          allocationPct={satPct}
          holdings={portfolio.holdings}
          onChange={(holdings) => onPortfolioChange({ ...portfolio, holdings })}
        />
      </div>

      {/* Benchmark */}
      <div className="border border-border rounded-xl p-5 bg-surface">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h3 className="font-semibold text-text">Benchmark</h3>
            <p className="text-sm text-text-muted">What you're comparing against</p>
          </div>
          <input
            type="text"
            value={benchmark.name}
            onChange={(e) => onBenchmarkChange({ ...benchmark, name: e.target.value })}
            className="px-3 py-1.5 border border-border rounded-lg text-sm bg-surface focus:outline-none focus:ring-2 focus:ring-primary/30"
            placeholder="60/40 Benchmark"
          />
        </div>
        <div className="space-y-3">
          {benchmark.holdings.map((h, i) => (
            <HoldingRow
              key={i}
              holding={h}
              onChange={(updated) => {
                const newHoldings = [...benchmark.holdings];
                newHoldings[i] = updated;
                onBenchmarkChange({ ...benchmark, holdings: newHoldings });
              }}
              onRemove={() => {
                const newHoldings = benchmark.holdings.filter((_, j) => j !== i);
                onBenchmarkChange({ ...benchmark, holdings: newHoldings });
              }}
            />
          ))}
        </div>
        <button
          onClick={() =>
            onBenchmarkChange({
              ...benchmark,
              holdings: [
                ...benchmark.holdings,
                { ticker: '', weight: 0, asset_class: 'equity', sleeve: 'core' as const },
              ],
            })
          }
          className="mt-3 flex items-center gap-1.5 text-sm text-primary hover:text-primary-dark transition-colors"
        >
          <Plus size={16} /> Add Holding
        </button>
      </div>
    </div>
  );
}
