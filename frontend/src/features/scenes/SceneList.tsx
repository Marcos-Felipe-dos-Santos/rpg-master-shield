import { useState, useEffect } from 'react';
import { api } from '../../lib/api';

const STATUSES = ['prepared', 'used', 'delayed', 'discarded'];
const STATUS_LABELS: Record<string, string> = { prepared: '📋 Preparada', used: '✅ Usada', delayed: '⏸️ Adiada', discarded: '❌ Descartada' };
const STATUS_COLORS: Record<string, string> = {
  prepared: 'bg-[var(--color-accent-blue)]/20 text-[var(--color-accent-blue)]',
  used: 'bg-[var(--color-accent-emerald)]/20 text-[var(--color-accent-emerald)]',
  delayed: 'bg-yellow-500/20 text-yellow-400',
  discarded: 'bg-red-500/20 text-red-400',
};

export function SceneList({ campaign }: { campaign: string }) {
  const [scenes, setScenes] = useState<any[]>([]);
  const [title, setTitle] = useState('');
  const [content, setContent] = useState('');
  const [location, setLocation] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [toast, setToast] = useState('');

  const showToast = (msg: string) => { setToast(msg); setTimeout(() => setToast(''), 2500); };

  const load = async () => {
    setLoading(true);
    try { setScenes(await api.getScenes(campaign)); }
    catch (e: any) { setError(e.message); }
    finally { setLoading(false); }
  };
  useEffect(() => { load(); }, [campaign]);

  const create = async () => {
    if (!title.trim()) { setError('Título é obrigatório.'); return; }
    setError('');
    try {
      await api.createScene(campaign, { title, content, location });
      setTitle(''); setContent(''); setLocation(''); load();
      showToast('Cena criada!');
    } catch (e: any) { setError(e.message); }
  };

  const changeStatus = async (id: number, status: string) => {
    try { await api.updateScene(campaign, id, { status }); load(); }
    catch (e: any) { setError(e.message); }
  };

  return (
    <div>
      {toast && <div className="fixed top-4 right-4 z-50 px-4 py-2 bg-[var(--color-accent-emerald)] text-black text-sm font-semibold rounded-lg shadow-lg animate-pulse">✓ {toast}</div>}
      <h2 className="font-[family-name:var(--font-heading)] text-xl text-[var(--color-accent-gold)] font-bold mb-4">🎬 Cenas</h2>
      {error && <div className="mb-4 p-3 bg-red-500/10 border border-red-500/30 rounded-lg text-red-400 text-sm">⚠️ {error}</div>}
      <div className="bg-[var(--color-bg-card)] p-4 rounded-lg border border-[var(--color-border)] mb-4 space-y-3">
        <input value={title} onChange={e => setTitle(e.target.value)} placeholder="Título da cena *"
          className="w-full p-2 bg-[var(--color-bg-primary)] border border-[var(--color-border)] rounded text-sm text-[var(--color-text-primary)] outline-none focus:border-[var(--color-accent-gold)]" />
        <input value={location} onChange={e => setLocation(e.target.value)} placeholder="Localização"
          className="w-full p-2 bg-[var(--color-bg-primary)] border border-[var(--color-border)] rounded text-sm text-[var(--color-text-primary)] outline-none focus:border-[var(--color-accent-gold)]" />
        <textarea value={content} onChange={e => setContent(e.target.value)} placeholder="Descrição..."
          className="w-full p-2 h-20 bg-[var(--color-bg-primary)] border border-[var(--color-border)] rounded text-sm text-[var(--color-text-primary)] outline-none resize-y focus:border-[var(--color-accent-gold)]" />
        <button onClick={create} className="px-4 py-2 bg-[var(--color-accent-gold)] text-black text-sm rounded font-semibold hover:brightness-110 transition cursor-pointer">+ Criar Cena</button>
      </div>
      {loading ? (
        <div className="text-[var(--color-text-secondary)] animate-pulse">Carregando...</div>
      ) : scenes.length === 0 ? (
        <div className="text-center py-8 text-[var(--color-text-secondary)]"><div className="text-3xl mb-2">🎬</div><p className="text-sm">Nenhuma cena ainda.</p></div>
      ) : (
        <div className="space-y-2">
          {scenes.map(s => (
            <div key={s.id} className="bg-[var(--color-bg-card)] p-4 rounded-lg border border-[var(--color-border)]">
              <div className="flex items-center justify-between mb-2">
                <div>
                  <h3 className="font-semibold">{s.title}</h3>
                  {s.location && <span className="text-xs text-[var(--color-text-secondary)]">📍 {s.location}</span>}
                </div>
                <div className="flex items-center gap-2">
                  <span className={`px-2 py-0.5 rounded text-xs ${STATUS_COLORS[s.status] || ''}`}>{STATUS_LABELS[s.status]}</span>
                  <button onClick={() => api.deleteScene(campaign, s.id).then(load)} className="text-red-400 text-xs hover:text-red-300 cursor-pointer">✕</button>
                </div>
              </div>
              {s.content && <p className="text-sm text-[var(--color-text-secondary)] mb-3">{s.content}</p>}
              <div className="flex gap-1 flex-wrap">
                {STATUSES.map(st => (
                  <button key={st} onClick={() => changeStatus(s.id, st)} disabled={s.status === st}
                    className={`px-2 py-1 text-xs rounded border transition cursor-pointer ${s.status === st ? 'border-[var(--color-accent-gold)] text-[var(--color-accent-gold)]' : 'border-[var(--color-border)] text-[var(--color-text-secondary)] hover:bg-[var(--color-bg-hover)]'}`}>
                    {STATUS_LABELS[st]}
                  </button>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
