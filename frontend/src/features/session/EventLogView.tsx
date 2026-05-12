import { useState, useEffect, useMemo } from 'react';
import { api } from '../../lib/api';

export function EventLogView({ campaign, sessionId, refreshFlag }: { campaign: string, sessionId?: number, refreshFlag: number }) {
  const [events, setEvents] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [manualTitle, setManualTitle] = useState('');
  
  // Filters
  const [limit, setLimit] = useState(50);
  const [categoryFilter, setCategoryFilter] = useState('all');

  const load = async () => {
    setError('');
    try {
      const data = await api.getEvents(campaign, limit);
      setEvents(data);
    } catch (e: any) { setError(e.message || 'Falha ao carregar log de eventos'); }
    finally { setLoading(false); }
  };

  useEffect(() => { load(); }, [campaign, refreshFlag, limit]);

  const create = async () => {
    if (!manualTitle.trim()) return;
    setError('');
    try {
      await api.createEvent(campaign, { title: manualTitle, event_type: 'manual', session_id: sessionId });
      setManualTitle('');
      load();
    } catch (e: any) { setError(e.message || 'Falha ao registrar evento'); }
  };

  const getIcon = (type: string) => {
    switch(type) {
      case 'session_event': return '🎭';
      case 'dice_roll': return '🎲';
      case 'secret_revealed': return '🔓';
      case 'scene_used': return '🎬';
      case 'faction_change': return '🏴';
      case 'threat_clock_advanced': return '⏱️';
      case 'quick_note_transformed': return '✨';
      default: return '📝';
    }
  };

  const filteredEvents = useMemo(() => {
    if (categoryFilter === 'all') return events;
    return events.filter(e => e.event_type === categoryFilter);
  }, [events, categoryFilter]);

  const categories = [
    { id: 'all', label: 'Todos' },
    { id: 'manual', label: 'Manual' },
    { id: 'session_event', label: 'Sessão' },
    { id: 'dice_roll', label: 'Dados' },
    { id: 'secret_revealed', label: 'Segredos' },
    { id: 'scene_used', label: 'Cenas' },
    { id: 'faction_change', label: 'Facções' },
    { id: 'threat_clock_advanced', label: 'Relógios' },
    { id: 'quick_note_transformed', label: 'Notas' }
  ];

  return (
    <div className="flex flex-col h-full bg-[var(--color-bg-card)] border border-[var(--color-border)] rounded-lg overflow-hidden">
      <div className="p-3 border-b border-[var(--color-border)] bg-[var(--color-bg-primary)]">
        <div className="flex justify-between items-center mb-2">
          <h3 className="font-bold text-[var(--color-text-primary)] text-sm">📜 Log de Eventos</h3>
          <div className="flex gap-2 text-xs">
            <select value={categoryFilter} onChange={e => setCategoryFilter(e.target.value)} className="bg-[var(--color-bg-secondary)] border border-[var(--color-border)] rounded p-1 outline-none">
              {categories.map(c => <option key={c.id} value={c.id}>{c.label}</option>)}
            </select>
            <select value={limit} onChange={e => setLimit(Number(e.target.value))} className="bg-[var(--color-bg-secondary)] border border-[var(--color-border)] rounded p-1 outline-none">
              <option value={30}>30</option>
              <option value={50}>50</option>
              <option value={100}>100</option>
              <option value={200}>200</option>
            </select>
          </div>
        </div>
        <div className="flex gap-2">
          <input value={manualTitle} onChange={e => setManualTitle(e.target.value)} placeholder="Registrar acontecimento..."
            onKeyDown={e => e.key === 'Enter' && create()}
            className="flex-1 p-1.5 bg-[var(--color-bg-secondary)] border border-[var(--color-border)] rounded text-xs text-[var(--color-text-primary)] outline-none" />
          <button onClick={create} className="px-3 py-1.5 bg-[var(--color-bg-hover)] text-xs font-bold rounded hover:bg-[var(--color-border)] cursor-pointer">Log</button>
        </div>
      </div>
      
      <div className="flex-1 overflow-y-auto p-3 space-y-2">
        {error && <div className="mb-2 p-1.5 bg-red-500/10 border border-red-500/30 rounded text-red-400 text-xs">⚠️ {error}</div>}
        {loading && <p className="text-xs text-[var(--color-text-secondary)]">Carregando log...</p>}
        {!loading && filteredEvents.length === 0 && <p className="text-xs text-[var(--color-text-secondary)]">Nenhum evento registrado.</p>}
        {filteredEvents.map(ev => (
          <div key={ev.id} className="text-sm flex gap-2 items-start">
            <span className="text-[10px] text-[var(--color-text-secondary)] mt-0.5 whitespace-nowrap">
              {new Date(ev.created_at + 'Z').toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
            </span>
            <span title={ev.event_type}>{getIcon(ev.event_type)}</span>
            <span className="text-[var(--color-text-primary)] break-words">{ev.title}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
