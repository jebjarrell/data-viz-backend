import { Trash2 } from 'lucide-react';
import type { AssetClass, Holding } from '../../types';
import { ASSET_CLASS_LABELS } from '../../types';

interface Props {
  holding: Holding;
  onChange: (h: Holding) => void;
  onRemove: () => void;
}

const ASSET_CLASSES: AssetClass[] = ['equity', 'fixed_income', 'commodity', 'alternative', 'cash'];

export default function HoldingRow({ holding, onChange, onRemove }: Props) {
  return (
    <div className="flex items-center gap-3 group">
      <input
        type="text"
        value={holding.ticker}
        onChange={(e) => onChange({ ...holding, ticker: e.target.value.toUpperCase() })}
        placeholder="TICKER"
        className="w-24 px-3 py-2 border border-border rounded-lg text-sm font-mono uppercase bg-surface focus:outline-none focus:ring-2 focus:ring-primary/30"
      />
      <select
        value={holding.asset_class}
        onChange={(e) => onChange({ ...holding, asset_class: e.target.value as AssetClass })}
        className="px-3 py-2 border border-border rounded-lg text-sm bg-surface focus:outline-none focus:ring-2 focus:ring-primary/30"
      >
        {ASSET_CLASSES.map((ac) => (
          <option key={ac} value={ac}>{ASSET_CLASS_LABELS[ac]}</option>
        ))}
      </select>
      <div className="flex items-center gap-2 flex-1">
        <input
          type="range"
          min={0}
          max={100}
          value={Math.round(holding.weight * 100)}
          onChange={(e) => onChange({ ...holding, weight: Number(e.target.value) / 100 })}
          className="flex-1 accent-primary"
        />
        <span className="text-sm font-medium w-12 text-right tabular-nums">
          {Math.round(holding.weight * 100)}%
        </span>
      </div>
      <button
        onClick={onRemove}
        className="p-1.5 text-text-muted hover:text-danger rounded transition-colors opacity-0 group-hover:opacity-100"
        title="Remove holding"
      >
        <Trash2 size={16} />
      </button>
    </div>
  );
}
