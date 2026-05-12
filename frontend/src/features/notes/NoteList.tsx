import { useState, useEffect } from 'react';
import { api } from '../../lib/api';

export function NoteList({ campaign }: { campaign: string }) {
  const [notes, setNotes] = useState<any[]>([]);
  const [selected, setSelected] = useState<any>(null);
  const [backlinks, setBacklinks] = useState<any[]>([]);
  const [title, setTitle] = useState('');
  const [content, setContent] = useState('');
  const [editing, setEditing] = useState(false);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [toast, setToast] = useState('');

  const showToast = (msg: string) => { setToast(msg); setTimeout(() => setToast(''), 2500); };

  const load = async () => {
    setLoading(true);
    try {
      const data = await api.getNotes(campaign);
      setNotes(data);
    } catch (e: any) { setError(e.message); }
    finally { setLoading(false); }
  };

  useEffect(() => { load(); }, [campaign]);

  const create = async () => {
    if (!title.trim()) { setError('Título é obrigatório.'); return; }
    setSaving(true); setError('');
    try {
      const n = await api.createNote(campaign, { title, content });
      setTitle(''); setContent('');
      await load(); select(n.id);
      showToast('Nota criada!');
    } catch (e: any) { setError(e.message); }
    finally { setSaving(false); }
  };

  const select = async (id: number) => {
    try {
      const n = await api.getNote(campaign, id);
      setSelected(n); setEditing(false); setError('');
      api.getBacklinks(campaign, id).then(setBacklinks).catch(() => setBacklinks([]));
    } catch (e: any) { setError(e.message); }
  };

  const save = async () => {
    if (!selected) return;
    setSaving(true); setError('');
    try {
      const n = await api.updateNote(campaign, selected.id, { content });
      setSelected(n); setEditing(false); await load();
      showToast('Nota salva!');
    } catch (e: any) { setError(e.message); }
    finally { setSaving(false); }
  };

  const startEdit = () => { setContent(selected.content); setEditing(true); };

  const deleteNote = async () => {
    if (!selected || !confirm(`Excluir nota "${selected.title}"?`)) return;
    try {
      await api.deleteNote(campaign, selected.id);
      setSelected(null); await load();
      showToast('Nota excluída.');
    } catch (e: any) { setError(e.message); }
  };

  const renderContent = (text: string) => {
    return text.replace(/\[\[(.+?)\]\]/g, '<span class="text-[var(--color-accent-gold)] cursor-pointer font-semibold">🔗 $1</span>');
  };

  return (
    <div className="flex gap-6 h-[calc(100vh-3rem)]">
      {/* Toast */}
      {toast && (
        <div className="fixed top-4 right-4 z-50 px-4 py-2 bg-[var(--color-accent-emerald)] text-black text-sm font-semibold rounded-lg shadow-lg animate-pulse">
          ✓ {toast}
        </div>
      )}

      {/* Note list sidebar */}
      <div className="w-64 shrink-0 space-y-3">
        <h2 className="font-[family-name:var(--font-heading)] text-xl text-[var(--color-accent-gold)] font-bold">📝 Notas</h2>

        {error && <div className="p-2 bg-red-500/10 border border-red-500/30 rounded text-red-400 text-xs">⚠️ {error}</div>}

        <div className="space-y-2">
          <input value={title} onChange={e => setTitle(e.target.value)} placeholder="Nova nota... *"
            className="w-full p-2 bg-[var(--color-bg-primary)] border border-[var(--color-border)] rounded text-sm text-[var(--color-text-primary)] focus:border-[var(--color-accent-gold)] outline-none"
            onKeyDown={e => e.key === 'Enter' && create()} />
          {title && (
            <button onClick={create} disabled={saving}
              className="w-full py-1 bg-[var(--color-accent-gold)] text-black text-sm rounded font-semibold hover:brightness-110 transition cursor-pointer disabled:opacity-50">
              {saving ? 'Criando...' : 'Criar'}
            </button>
          )}
        </div>

        {loading ? (
          <div className="text-sm text-[var(--color-text-secondary)] animate-pulse py-4 text-center">Carregando...</div>
        ) : notes.length === 0 ? (
          <div className="text-center py-6 text-[var(--color-text-secondary)] text-sm">
            <div className="text-2xl mb-1">📄</div>
            Nenhuma nota ainda.
          </div>
        ) : (
          <div className="space-y-1 overflow-y-auto max-h-[calc(100vh-14rem)]">
            {notes.map(n => (
              <button key={n.id} onClick={() => select(n.id)}
                className={`w-full text-left px-3 py-2 rounded text-sm transition cursor-pointer ${selected?.id === n.id ? 'bg-[var(--color-accent-gold)]/15 text-[var(--color-accent-gold)]' : 'text-[var(--color-text-secondary)] hover:bg-[var(--color-bg-hover)]'}`}>
                {n.title}
              </button>
            ))}
          </div>
        )}
      </div>

      {/* Note content */}
      <div className="flex-1 bg-[var(--color-bg-card)] rounded-lg border border-[var(--color-border)] p-6 overflow-y-auto">
        {selected ? (
          <>
            <div className="flex items-center justify-between mb-4">
              <h3 className="font-[family-name:var(--font-heading)] text-2xl text-[var(--color-accent-gold)]">{selected.title}</h3>
              <div className="flex gap-2">
                {!editing ? (
                  <button onClick={startEdit} className="px-3 py-1 text-sm border border-[var(--color-border)] rounded hover:bg-[var(--color-bg-hover)] transition cursor-pointer">✏️ Editar</button>
                ) : (
                  <button onClick={save} disabled={saving}
                    className="px-3 py-1 text-sm bg-[var(--color-accent-emerald)] text-black rounded font-semibold hover:brightness-110 transition cursor-pointer disabled:opacity-50">
                    {saving ? 'Salvando...' : '💾 Salvar'}
                  </button>
                )}
                <button onClick={deleteNote}
                  className="px-3 py-1 text-sm border border-red-500/30 text-red-400 rounded hover:bg-red-500/10 transition cursor-pointer">🗑️ Excluir</button>
              </div>
            </div>
            {selected.tags?.length > 0 && (
              <div className="flex gap-1 mb-3">{selected.tags.map((t: string) => <span key={t} className="px-2 py-0.5 bg-[var(--color-accent-blue)]/20 text-[var(--color-accent-blue)] rounded text-xs">{t}</span>)}</div>
            )}
            {editing ? (
              <div>
                <textarea value={content} onChange={e => setContent(e.target.value)}
                  className="w-full h-64 p-3 bg-[var(--color-bg-primary)] border border-[var(--color-border)] rounded text-sm text-[var(--color-text-primary)] font-mono focus:border-[var(--color-accent-gold)] outline-none resize-y" />
                <p className="text-xs text-[var(--color-text-secondary)] mt-1">Use [[Nome da Nota]] para criar links entre notas</p>
              </div>
            ) : (
              <div className="prose prose-invert text-sm leading-relaxed whitespace-pre-wrap" dangerouslySetInnerHTML={{ __html: renderContent(selected.content || '') }} />
            )}
            {selected.links?.length > 0 && (
              <div className="mt-4 pt-4 border-t border-[var(--color-border)]">
                <h4 className="text-sm font-semibold text-[var(--color-text-secondary)] mb-2">🔗 Links nesta nota:</h4>
                <div className="flex flex-wrap gap-1">{[...new Set(selected.links as string[])].map((l: string) => <span key={l} className="px-2 py-0.5 bg-[var(--color-accent-gold)]/15 text-[var(--color-accent-gold)] rounded text-xs">[[{l}]]</span>)}</div>
              </div>
            )}
            {backlinks.length > 0 && (
              <div className="mt-4 pt-4 border-t border-[var(--color-border)]">
                <h4 className="text-sm font-semibold text-[var(--color-text-secondary)] mb-2">← Backlinks:</h4>
                <div className="flex flex-wrap gap-1">{backlinks.map((b: any) => <span key={b.slug} className="px-2 py-0.5 bg-[var(--color-accent-crimson)]/20 text-[var(--color-accent-crimson)] rounded text-xs cursor-pointer">{b.title}</span>)}</div>
              </div>
            )}
          </>
        ) : (
          <div className="flex flex-col items-center justify-center h-full text-[var(--color-text-secondary)]">
            <div className="text-4xl mb-3">📝</div>
            <p>Selecione ou crie uma nota para começar.</p>
            <p className="text-xs mt-1">Use [[Nome]] no conteúdo para linkar notas</p>
          </div>
        )}
      </div>
    </div>
  );
}
