import { useState, useEffect } from 'react';
import { api } from '../../lib/api';

export function QuickNoteForm({ campaign, sessionId, onNoteAdded }: { campaign: string, sessionId: number, onNoteAdded: () => void }) {
  const [content, setContent] = useState('');
  const [type, setType] = useState('note');
  const [notes, setNotes] = useState<any[]>([]);
  const [error, setError] = useState('');

  const load = async () => {
    setError('');
    try {
      const data = await api.getQuickNotes(campaign, sessionId);
      setNotes(data.reverse()); // latest first
    } catch (e: any) { setError(e.message || 'Falha ao carregar notas rápidas'); }
  };

  useEffect(() => { load(); }, [campaign, sessionId]);

  const submit = async () => {
    if (!content.trim()) return;
    setError('');
    try {
      await api.createQuickNote(campaign, sessionId, { content, type });
      if (type === 'event' || type === 'consequence') {
          api.createEvent(campaign, { title: content, event_type: 'session_event', session_id: sessionId }).catch(() => {});
          onNoteAdded(); // trigger event log refresh
      }
      setContent('');
      load();
    } catch (e: any) { setError(e.message || 'Falha ao criar nota rápida'); }
  };

  const deleteNote = async (id: number) => {
    await api.deleteQuickNote(campaign, sessionId, id);
    load();
  };

  const transformNote = async (id: number) => {
    try {
      await api.transformQuickNote(campaign, sessionId, id);
      onNoteAdded(); // Refresh Event Log and other parts if needed
      load();
    } catch (e: any) {
      setError(e.message || 'Falha ao transformar nota');
    }
  };

  const typeIcons: Record<string, string> = {
    note: '📝', event: '🚩', npc: '👤', location: '📍', consequence: '⚠️', todo: '✅'
  };

  return (
    <div className="flex flex-col h-full">
      <div className="bg-[var(--color-bg-primary)] p-3 rounded-lg border border-[var(--color-border)] mb-4 shrink-0">
        <textarea 
          value={content} onChange={e => setContent(e.target.value)} 
          placeholder="Anotação rápida..."
          className="w-full bg-[var(--color-bg-secondary)] border border-[var(--color-border)] rounded p-2 text-sm text-[var(--color-text-primary)] outline-none min-h-[80px] resize-none mb-2 focus:border-[var(--color-accent-gold)] transition"
          onKeyDown={e => e.key === 'Enter' && (e.ctrlKey || e.metaKey) && submit()}
        />
        <div className="flex justify-between items-center">
          <select value={type} onChange={e => setType(e.target.value)} className="p-1 bg-[var(--color-bg-secondary)] border border-[var(--color-border)] rounded text-xs outline-none focus:border-[var(--color-accent-gold)]">
            {Object.entries(typeIcons).map(([k, v]) => <option key={k} value={k}>{v} {k}</option>)}
          </select>
          <button onClick={submit} className="px-3 py-1 bg-[var(--color-accent-emerald)] text-black text-xs font-bold rounded hover:brightness-110 cursor-pointer">
            Salvar (Ctrl+Enter)
          </button>
        </div>
        {error && <div className="mt-2 p-1.5 bg-red-500/10 border border-red-500/30 rounded text-red-400 text-xs">⚠️ {error}</div>}
      </div>

      <div className="flex-1 overflow-y-auto space-y-2 pr-1 min-h-[200px]">
        <h3 className="text-xs font-bold text-[var(--color-text-secondary)] uppercase tracking-wider mb-2">Notas da Sessão</h3>
        {notes.length === 0 && <p className="text-xs text-[var(--color-text-secondary)]">Nenhuma nota rápida ainda. Use este espaço para rascunhos durante a sessão.</p>}
        {notes.map(n => (
          <div key={n.id} className="p-2 bg-[var(--color-bg-card)] border border-[var(--color-border)] rounded group relative">
            <div className="flex items-start gap-2 pr-12">
              <span className="text-sm shrink-0" title={n.type}>{typeIcons[n.type] || '📝'}</span>
              <p className="text-sm text-[var(--color-text-primary)] whitespace-pre-wrap">{n.content}</p>
            </div>
            <div className="absolute top-1 right-1 opacity-0 group-hover:opacity-100 flex gap-1">
              <button onClick={() => transformNote(n.id)} className="text-[var(--color-text-secondary)] hover:text-[var(--color-accent-emerald)] cursor-pointer text-xs p-1" title="Transformar em Nota Permanente">
                ✨
              </button>
              <button onClick={() => deleteNote(n.id)} className="text-[var(--color-text-secondary)] hover:text-red-400 cursor-pointer text-xs p-1" title="Excluir">
                ✕
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
