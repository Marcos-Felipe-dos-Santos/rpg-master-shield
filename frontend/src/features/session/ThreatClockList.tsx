import { useState, useEffect } from 'react';
import { api } from '../../lib/api';

export function ThreatClockList({ campaign, onAction }: { campaign: string, onAction?: () => void }) {
  const [clocks, setClocks] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [newTitle, setNewTitle] = useState('');
  const [newMax, setNewMax] = useState(4);

  const load = async () => {
    setError('');
    try {
      const data = await api.getThreatClocks(campaign);
      setClocks(data.filter((c: any) => c.status === 'active'));
    } catch (e: any) { setError(e.message || 'Falha ao carregar relógios'); }
    finally { setLoading(false); }
  };

  useEffect(() => { load(); }, [campaign]);

  const create = async () => {
    if (!newTitle.trim()) return;
    setError('');
    try {
      await api.createThreatClock(campaign, { title: newTitle, max_value: newMax });
      setNewTitle('');
      load();
      api.createEvent(campaign, { title: `Relógio criado: ${newTitle}`, event_type: 'manual' }).catch(() => {});
      if (onAction) onAction();
    } catch (e: any) { setError(e.message || 'Falha ao criar relógio'); }
  };

  const advance = async (id: number, current: number, max: number, title: string) => {
    if (current >= max) return;
    setError('');
    try {
      await api.advanceThreatClock(campaign, id);
      load();
      if (onAction) onAction();
      if (current + 1 === max) {
        api.createEvent(campaign, { title: `Relógio completo: ${title}`, event_type: 'threat_clock_advanced' }).catch(() => {});
      }
    } catch (e: any) { setError(e.message || 'Falha ao avançar relógio'); }
  };

  const reduce = async (id: number, current: number) => {
    if (current <= 0) return;
    setError('');
    try {
      await api.reduceThreatClock(campaign, id);
      load();
      if (onAction) onAction();
    } catch (e: any) { setError(e.message || 'Falha ao reduzir relógio'); }
  };

  const complete = async (id: number) => {
    await api.updateThreatClock(campaign, id, { status: 'completed' });
    load();
    if (onAction) onAction();
  };

  if (loading) return <div className="animate-pulse text-sm text-[var(--color-text-secondary)]">Carregando relógios...</div>;

  return (
    <div className="bg-[var(--color-bg-card)] border border-[var(--color-border)] rounded-lg p-4">
      <h3 className="font-bold text-[var(--color-accent-gold)] mb-3 flex justify-between items-center">
        <span>⏱️ Threat Clocks</span>
      </h3>
      
      <div className="flex gap-2 mb-4">
        <input value={newTitle} onChange={e => setNewTitle(e.target.value)} placeholder="Novo relógio..."
          className="flex-1 p-1.5 bg-[var(--color-bg-primary)] border border-[var(--color-border)] rounded text-xs text-[var(--color-text-primary)] outline-none" />
        <select value={newMax} onChange={e => setNewMax(Number(e.target.value))} className="p-1.5 bg-[var(--color-bg-primary)] border border-[var(--color-border)] rounded text-xs text-[var(--color-text-primary)] outline-none">
          <option value={4}>4</option>
          <option value={6}>6</option>
          <option value={8}>8</option>
        </select>
        <button onClick={create} className="px-2 py-1.5 bg-[var(--color-accent-gold)] text-black text-xs font-bold rounded hover:brightness-110 cursor-pointer">+</button>
      </div>

      {error && <div className="mb-2 p-1.5 bg-red-500/10 border border-red-500/30 rounded text-red-400 text-xs">⚠️ {error}</div>}

      <div className="space-y-3">
        {clocks.length === 0 && <p className="text-xs text-[var(--color-text-secondary)]">Nenhum relógio ativo. Crie um relógio para acompanhar ameaças fora da visão dos jogadores.</p>}
        {clocks.map(c => (
          <div key={c.id} className="border border-[var(--color-border)] rounded p-2 bg-[var(--color-bg-primary)]">
            <div className="flex justify-between items-center mb-1">
              <span className="text-sm font-semibold truncate">{c.title}</span>
              <span className="text-xs text-[var(--color-accent-gold)] font-mono">{c.current_value}/{c.max_value}</span>
            </div>
            {/* Progress bar visual */}
            <div className="flex gap-1 mb-2">
              {Array.from({ length: c.max_value }).map((_, i) => (
                <div key={i} className={`h-2 flex-1 rounded-sm ${i < c.current_value ? 'bg-[var(--color-accent-crimson)]' : 'bg-[var(--color-bg-secondary)] border border-[var(--color-border)]'}`} />
              ))}
            </div>
            <div className="flex gap-1 justify-end">
              <button onClick={() => reduce(c.id, c.current_value)} disabled={c.current_value <= 0} className="px-2 py-0.5 bg-[var(--color-bg-secondary)] text-[var(--color-text-secondary)] text-xs rounded hover:text-white disabled:opacity-50 cursor-pointer">-</button>
              <button onClick={() => advance(c.id, c.current_value, c.max_value, c.title)} disabled={c.current_value >= c.max_value} className="px-2 py-0.5 bg-[var(--color-bg-secondary)] text-[var(--color-text-secondary)] text-xs rounded hover:text-white disabled:opacity-50 cursor-pointer">+</button>
              <button onClick={() => complete(c.id)} className="px-2 py-0.5 bg-[var(--color-accent-emerald)]/20 text-[var(--color-accent-emerald)] text-xs rounded hover:bg-[var(--color-accent-emerald)]/30 cursor-pointer">✓</button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
