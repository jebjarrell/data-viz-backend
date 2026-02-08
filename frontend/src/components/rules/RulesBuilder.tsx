import { Plus } from 'lucide-react';
import type { RebalanceConfig, RebalanceFrequency, RebalanceRule } from '../../types';
import { FREQUENCY_LABELS } from '../../types';
import RuleRow from './RuleRow';

interface Props {
  config: RebalanceConfig;
  onChange: (c: RebalanceConfig) => void;
}

const FREQUENCIES: RebalanceFrequency[] = ['monthly', 'quarterly', 'semiannual', 'annual'];

function emptyRule(): RebalanceRule {
  return {
    name: 'New Rule',
    description: '',
    metric: 'momentum_3m',
    ticker: '',
    operator: 'lt',
    threshold: -5,
    actions: [{ action_type: 'reduce_weight', target_ticker: '', value: 0.5 }],
    priority: 100,
  };
}

export default function RulesBuilder({ config, onChange }: Props) {
  return (
    <div className="space-y-6">
      {/* Frequency + drift toggle */}
      <div className="grid gap-4 sm:grid-cols-2">
        <div>
          <label className="block text-sm font-medium text-text mb-1.5">Rebalance Frequency</label>
          <select
            value={config.frequency}
            onChange={(e) => onChange({ ...config, frequency: e.target.value as RebalanceFrequency })}
            className="w-full px-4 py-2.5 border border-border rounded-lg bg-surface focus:outline-none focus:ring-2 focus:ring-primary/30"
          >
            {FREQUENCIES.map((f) => (
              <option key={f} value={f}>{FREQUENCY_LABELS[f]}</option>
            ))}
          </select>
        </div>
        <div className="flex items-end">
          <label className="flex items-center gap-3 cursor-pointer">
            <input
              type="checkbox"
              checked={config.drift_rebalance}
              onChange={(e) => onChange({ ...config, drift_rebalance: e.target.checked })}
              className="w-5 h-5 accent-primary rounded"
            />
            <div>
              <p className="text-sm font-medium text-text">Drift Rebalance</p>
              <p className="text-xs text-text-muted">Reset to targets at each period even if no rules fire</p>
            </div>
          </label>
        </div>
      </div>

      {/* Rules */}
      <div>
        <h3 className="font-semibold text-text mb-3">Trading Rules</h3>
        {config.rules.length === 0 ? (
          <div className="text-center py-8 border-2 border-dashed border-border rounded-xl text-text-muted">
            <p className="text-sm mb-1">No rules defined yet</p>
            <p className="text-xs">The portfolio will simply rebalance to target weights at each period.</p>
          </div>
        ) : (
          <div className="space-y-3">
            {config.rules.map((rule, i) => (
              <RuleRow
                key={i}
                rule={rule}
                onChange={(updated) => {
                  const newRules = [...config.rules];
                  newRules[i] = updated;
                  onChange({ ...config, rules: newRules });
                }}
                onRemove={() => {
                  const newRules = config.rules.filter((_, j) => j !== i);
                  onChange({ ...config, rules: newRules });
                }}
              />
            ))}
          </div>
        )}

        <button
          onClick={() => onChange({ ...config, rules: [...config.rules, emptyRule()] })}
          className="mt-4 flex items-center gap-1.5 px-4 py-2 text-sm font-medium text-primary border border-primary/30 rounded-lg hover:bg-primary/5 transition-colors"
        >
          <Plus size={16} /> Add Rule
        </button>
      </div>
    </div>
  );
}
