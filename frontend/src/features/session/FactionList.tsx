import { useState, useEffect } from 'react';
import { api } from '../../lib/api';

export function FactionList({ campaign, onAction }: { campaign: string, onAction?: () => void }) {
  const [factions, setFactions] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [newName, setNewName] = useState('');

  const load = async () => {
    setError('');
    try {
      const reps = await api.getReputations(campaign);
      setFactions(reps.filter((f: any) => f.faction_status === 'active'));
    } catch (e: any) { setError(e.message || 'Falha ao carregar facções'); }
    finally { setLoading(false); }
  };

  useEffect(() => { load(); }, [campaign]);

  const create = async () => {
    if (!newName.trim()) return;
    setError('');
    try {
      await api.createFaction(campaign, { name: newName });
      setNewName('');
      load();
      api.createEvent(campaign, { title: `Facção inserida: ${newName}`, event_type: 'manual' }).catch(() => {});
      if (onAction) onAction();
    } catch (e: any) { setError(e.message || 'Falha ao criar facção'); }
  };

  const updateRep = async (id: number, current: number, change: number, name: string) => {
    const newVal = current + change;
    if (newVal < -5 || newVal > 5) return;
    setError('');
    try {
      await api.updateReputation(campaign, id, { value: newVal, notes: '' });
      load();
      api.createEvent(campaign, { title: `Reputação com ${name} mudou para ${newVal}`, event_type: 'faction_change' }).catch(() => {});
      if (onAction) onAction();
    } catch (e: any) { setError(e.message || 'Falha ao alterar reputação'); }
  };

  if (loading) return <div className="animate-pulse text-sm text-[var(--color-text-secondary)]">Carregando facções...</div>;

  return (
    <div className="bg-[var(--color-bg-card)] border border-[var(--color-border)] rounded-lg p-4">
      <h3 className="font-bold text-[var(--color-accent-blue)] mb-3 flex justify-between items-center">
        <span>🏴 Facções</span>
      </h3>
      
      <div className="flex gap-2 mb-4">
        <input value={newName} onChange={e => setNewName(e.target.value)} placeholder="Nova facção..."
          className="flex-1 p-1.5 bg-[var(--color-bg-primary)] border border-[var(--color-border)] rounded text-xs text-[var(--color-text-primary)] outline-none" />
        <button onClick={create} className="px-2 py-1.5 bg-[var(--color-accent-blue)] text-black text-xs font-bold rounded hover:brightness-110 cursor-pointer">+</button>
      </div>

      {error && <div className="mb-2 p-1.5 bg-red-500/10 border border-red-500/30 rounded text-red-400 text-xs">⚠️ {error}</div>}

      <div className="space-y-2">
        {factions.length === 0 && <p className="text-xs text-[var(--color-text-secondary)]">Nenhuma facção ativa. Crie facções para acompanhar reputação.</p>}
        {factions.map(f => {
          const color = f.value > 0 ? 'text-[var(--color-accent-emerald)]' : f.value < 0 ? 'text-[var(--color-accent-crimson)]' : 'text-[var(--color-text-secondary)]';
          return (
            <div key={f.faction_id} className="border border-[var(--color-border)] rounded p-2 bg-[var(--color-bg-primary)] flex justify-between items-center">
              <div>
                <div className="text-sm font-semibold truncate max-w-[120px]" title={f.faction_name}>{f.faction_name}</div>
                <div className={`text-[10px] uppercase font-bold ${color}`}>{f.label} ({f.value > 0 ? '+'+f.value : f.value})</div>
              </div>
              <div className="flex gap-1">
                <button onClick={() => updateRep(f.faction_id, f.value, -1, f.faction_name)} disabled={f.value <= -5} className="w-6 h-6 flex items-center justify-center bg-[var(--color-bg-secondary)] text-[var(--color-text-secondary)] text-xs rounded hover:text-white disabled:opacity-50 cursor-pointer">-</button>
                <button onClick={() => updateRep(f.faction_id, f.value, 1, f.faction_name)} disabled={f.value >= 5} className="w-6 h-6 flex items-center justify-center bg-[var(--color-bg-secondary)] text-[var(--color-text-secondary)] text-xs rounded hover:text-white disabled:opacity-50 cursor-pointer">+</button>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
