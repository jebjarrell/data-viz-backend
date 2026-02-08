import type { BacktestRequest, BacktestResult } from '../types';

const BASE = '/api';

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  if (!res.ok) {
    const body = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(body.detail || `Request failed: ${res.status}`);
  }
  return res.json();
}

export async function runBacktest(req: BacktestRequest): Promise<BacktestResult> {
  return request<BacktestResult>('/backtest/run', {
    method: 'POST',
    body: JSON.stringify(req),
  });
}

export async function saveBacktest(result: BacktestResult, name?: string): Promise<{ id: string }> {
  const params = name ? `?name=${encodeURIComponent(name)}` : '';
  return request(`/backtest/save${params}`, {
    method: 'POST',
    body: JSON.stringify(result),
  });
}

export async function listBacktests(): Promise<{ id: string; created_at: string; name: string }[]> {
  return request('/backtests');
}

export async function getBacktest(id: string): Promise<BacktestResult> {
  const data = await request<{ result: string }>(`/backtest/${id}`);
  return JSON.parse(data.result);
}

export async function deleteBacktest(id: string): Promise<void> {
  await request(`/backtest/${id}`, { method: 'DELETE' });
}

export function downloadCsv(result: BacktestResult): void {
  fetch(`${BASE}/backtest/export/csv`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(result),
  })
    .then((res) => res.blob())
    .then((blob) => {
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'backtest_results.csv';
      a.click();
      URL.revokeObjectURL(url);
    });
}
