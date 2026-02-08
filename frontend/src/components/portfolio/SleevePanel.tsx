import { Plus } from 'lucide-react';
import type { Holding, SleeveType } from '../../types';
import HoldingRow from './HoldingRow';

interface Props {
  title: string;
  sleeve: SleeveType;
  allocationPct: number;
  holdings: Holding[];
  onChange: (holdings: Holding[]) => void;
}

export default function SleevePanel({ title, sleeve, allocationPct, holdings, onChange }: Props) {
  const sleeveHoldings = holdings.filter((h) => h.sleeve === sleeve);
  const totalWeight = sleeveHoldings.reduce((s, h) => s + h.weight, 0);
  const isValid = Math.abs(totalWeight - 1.0) < 0.011;

  const updateHolding = (index: number, updated: Holding) => {
    const newHoldings = [...holdings];
    // Find the real index in the full array
    let count = 0;
    for (let i = 0; i < newHoldings.length; i++) {
      if (newHoldings[i].sleeve === sleeve) {
        if (count === index) {
          newHoldings[i] = updated;
          break;
        }
        count++;
      }
    }
    onChange(newHoldings);
  };

  const removeHolding = (index: number) => {
    const newHoldings = [...holdings];
    let count = 0;
    for (let i = 0; i < newHoldings.length; i++) {
      if (newHoldings[i].sleeve === sleeve) {
        if (count === index) {
          newHoldings.splice(i, 1);
          break;
        }
        count++;
      }
    }
    onChange(newHoldings);
  };

  const addHolding = () => {
    onChange([
      ...holdings,
      { ticker: '', weight: 0, asset_class: 'equity', sleeve },
    ]);
  };

  return (
    <div className="border border-border rounded-xl p-5 bg-surface">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="font-semibold text-text">{title}</h3>
          <p className="text-sm text-text-muted">{allocationPct}% of total portfolio</p>
        </div>
        <div className={`text-sm font-medium px-3 py-1 rounded-full ${
          isValid
            ? 'bg-accent/10 text-accent'
            : 'bg-danger/10 text-danger'
        }`}>
          {Math.round(totalWeight * 100)}% allocated
        </div>
      </div>

      <div className="space-y-3">
        {sleeveHoldings.map((h, i) => (
          <HoldingRow
            key={i}
            holding={h}
            onChange={(updated) => updateHolding(i, updated)}
            onRemove={() => removeHolding(i)}
          />
        ))}
      </div>

      <button
        onClick={addHolding}
        className="mt-3 flex items-center gap-1.5 text-sm text-primary hover:text-primary-dark transition-colors"
      >
        <Plus size={16} /> Add Holding
      </button>
    </div>
  );
}
