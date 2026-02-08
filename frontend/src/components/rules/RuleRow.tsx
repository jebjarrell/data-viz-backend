import { Trash2 } from 'lucide-react';
import type { RebalanceRule, RuleMetric, RuleOperator, RuleActionType } from '../../types';
import { METRIC_LABELS, OPERATOR_LABELS, ACTION_LABELS } from '../../types';

interface Props {
  rule: RebalanceRule;
  onChange: (r: RebalanceRule) => void;
  onRemove: () => void;
}

const METRICS: RuleMetric[] = [
  'momentum_1m', 'momentum_3m', 'momentum_6m', 'momentum_12m',
  'rel_momentum_3m', 'rel_momentum_6m', 'price_vs_sma200',
  'volatility_60d', 'drawdown',
];

const OPERATORS: RuleOperator[] = ['gt', 'lt', 'gte', 'lte'];
const ACTION_TYPES: RuleActionType[] = ['reduce_weight', 'increase_weight', 'replace_with', 'set_weight'];

export default function RuleRow({ rule, onChange, onRemove }: Props) {
  const action = rule.actions[0];
  const isReplace = action?.action_type === 'replace_with';

  const updateAction = (patch: Partial<typeof action>) => {
    onChange({
      ...rule,
      actions: [{ ...action, ...patch }],
    });
  };

  return (
    <div className="border border-border rounded-xl p-4 bg-surface space-y-3 group">
      {/* Rule name */}
      <div className="flex items-center justify-between">
        <input
          type="text"
          value={rule.name}
          onChange={(e) => onChange({ ...rule, name: e.target.value })}
          placeholder="Rule name"
          className="font-medium text-sm px-2 py-1 border-b border-transparent focus:border-primary bg-transparent focus:outline-none"
        />
        <button
          onClick={onRemove}
          className="p-1.5 text-text-muted hover:text-danger rounded transition-colors opacity-0 group-hover:opacity-100"
        >
          <Trash2 size={16} />
        </button>
      </div>

      {/* Condition sentence */}
      <div className="flex flex-wrap items-center gap-2 text-sm">
        <span className="text-text-muted font-medium">If</span>
        <input
          type="text"
          value={rule.ticker}
          onChange={(e) => onChange({ ...rule, ticker: e.target.value.toUpperCase() })}
          placeholder="TICKER"
          className="w-20 px-2 py-1.5 border border-border rounded-lg font-mono uppercase bg-surface-alt focus:outline-none focus:ring-2 focus:ring-primary/30"
        />
        <select
          value={rule.metric}
          onChange={(e) => onChange({ ...rule, metric: e.target.value as RuleMetric })}
          className="px-2 py-1.5 border border-border rounded-lg bg-surface-alt focus:outline-none focus:ring-2 focus:ring-primary/30"
        >
          {METRICS.map((m) => (
            <option key={m} value={m}>{METRIC_LABELS[m]}</option>
          ))}
        </select>
        <select
          value={rule.operator}
          onChange={(e) => onChange({ ...rule, operator: e.target.value as RuleOperator })}
          className="px-2 py-1.5 border border-border rounded-lg bg-surface-alt focus:outline-none focus:ring-2 focus:ring-primary/30"
        >
          {OPERATORS.map((op) => (
            <option key={op} value={op}>{OPERATOR_LABELS[op]}</option>
          ))}
        </select>
        <div className="flex items-center">
          <input
            type="number"
            value={rule.threshold}
            onChange={(e) => onChange({ ...rule, threshold: Number(e.target.value) })}
            className="w-20 px-2 py-1.5 border border-border rounded-lg text-right bg-surface-alt focus:outline-none focus:ring-2 focus:ring-primary/30"
          />
          <span className="ml-1 text-text-muted">%</span>
        </div>
      </div>

      {/* Action sentence */}
      <div className="flex flex-wrap items-center gap-2 text-sm">
        <span className="text-text-muted font-medium">Then</span>
        <select
          value={action?.action_type || 'reduce_weight'}
          onChange={(e) => updateAction({ action_type: e.target.value as RuleActionType })}
          className="px-2 py-1.5 border border-border rounded-lg bg-surface-alt focus:outline-none focus:ring-2 focus:ring-primary/30"
        >
          {ACTION_TYPES.map((at) => (
            <option key={at} value={at}>{ACTION_LABELS[at]}</option>
          ))}
        </select>

        {isReplace ? (
          <>
            <input
              type="text"
              value={action?.target_ticker || ''}
              onChange={(e) => updateAction({ target_ticker: e.target.value.toUpperCase() })}
              placeholder="FROM"
              className="w-20 px-2 py-1.5 border border-border rounded-lg font-mono uppercase bg-surface-alt focus:outline-none focus:ring-2 focus:ring-primary/30"
            />
            <span className="text-text-muted">with</span>
            <input
              type="text"
              value={action?.replacement_ticker || ''}
              onChange={(e) => updateAction({ replacement_ticker: e.target.value.toUpperCase() })}
              placeholder="TO"
              className="w-20 px-2 py-1.5 border border-border rounded-lg font-mono uppercase bg-surface-alt focus:outline-none focus:ring-2 focus:ring-primary/30"
            />
          </>
        ) : (
          <>
            <input
              type="text"
              value={action?.target_ticker || ''}
              onChange={(e) => updateAction({ target_ticker: e.target.value.toUpperCase() })}
              placeholder="TICKER"
              className="w-20 px-2 py-1.5 border border-border rounded-lg font-mono uppercase bg-surface-alt focus:outline-none focus:ring-2 focus:ring-primary/30"
            />
            <span className="text-text-muted">by</span>
            <div className="flex items-center">
              <input
                type="number"
                value={Math.round((action?.value || 0) * 100)}
                onChange={(e) => updateAction({ value: Number(e.target.value) / 100 })}
                className="w-16 px-2 py-1.5 border border-border rounded-lg text-right bg-surface-alt focus:outline-none focus:ring-2 focus:ring-primary/30"
              />
              <span className="ml-1 text-text-muted">%</span>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
