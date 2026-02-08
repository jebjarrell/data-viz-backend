import { useState } from 'react';
import { ChevronDown, ChevronRight } from 'lucide-react';
import type { RebalanceEvent } from '../../types';

interface Props {
  events: RebalanceEvent[];
}

export default function RebalanceLog({ events }: Props) {
  const [expanded, setExpanded] = useState<Set<number>>(new Set());

  const toggle = (i: number) => {
    setExpanded((prev) => {
      const next = new Set(prev);
      if (next.has(i)) next.delete(i);
      else next.add(i);
      return next;
    });
  };

  if (events.length === 0) {
    return (
      <div className="border border-border rounded-xl p-5 bg-surface text-center text-text-muted text-sm">
        No rebalance events occurred.
      </div>
    );
  }

  return (
    <div className="border border-border rounded-xl overflow-hidden bg-surface">
      <h3 className="font-semibold text-text px-5 py-4 border-b border-border bg-surface-alt">
        Rebalance Log ({events.length} events)
      </h3>
      <div className="max-h-96 overflow-y-auto">
        {events.map((ev, i) => {
          const isOpen = expanded.has(i);
          return (
            <div key={i} className="border-b border-border last:border-b-0">
              <button
                onClick={() => toggle(i)}
                className="w-full flex items-center gap-3 px-5 py-3 text-left hover:bg-surface-alt transition-colors"
              >
                {isOpen ? <ChevronDown size={14} /> : <ChevronRight size={14} />}
                <span className="text-sm font-mono tabular-nums text-text-muted w-24">
                  {ev.date}
                </span>
                <span className="text-sm text-text flex-1">
                  {ev.rule_name || 'Scheduled rebalance'}
                </span>
                <span className="text-xs text-text-muted">
                  {Object.keys(ev.trades).length} trades
                </span>
              </button>
              {isOpen && (
                <div className="px-5 pb-4 pl-12">
                  <table className="w-full text-xs">
                    <thead>
                      <tr className="text-text-muted">
                        <th className="text-left py-1">Ticker</th>
                        <th className="text-right py-1">Trade ($)</th>
                        <th className="text-right py-1">Old Weight</th>
                        <th className="text-right py-1">New Weight</th>
                      </tr>
                    </thead>
                    <tbody>
                      {Object.keys(ev.new_weights)
                        .sort()
                        .map((ticker) => (
                          <tr key={ticker} className="border-t border-border/50">
                            <td className="py-1 font-mono">{ticker}</td>
                            <td className={`py-1 text-right font-mono tabular-nums ${
                              (ev.trades[ticker] || 0) >= 0 ? 'text-positive' : 'text-negative'
                            }`}>
                              {ev.trades[ticker]
                                ? `${ev.trades[ticker] >= 0 ? '+' : ''}$${ev.trades[ticker].toLocaleString()}`
                                : '—'}
                            </td>
                            <td className="py-1 text-right font-mono tabular-nums text-text-muted">
                              {((ev.old_weights[ticker] || 0) * 100).toFixed(1)}%
                            </td>
                            <td className="py-1 text-right font-mono tabular-nums">
                              {((ev.new_weights[ticker] || 0) * 100).toFixed(1)}%
                            </td>
                          </tr>
                        ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
