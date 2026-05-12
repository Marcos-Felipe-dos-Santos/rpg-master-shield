import { useState, useEffect } from 'react';
import { api } from '../../lib/api';

const STATUSES = ['hidden', 'rumor', 'partial', 'revealed', 'resolved'];
const STATUS_LABELS: Record<string, string> = { hidden: '🔒 Oculto', rumor: '👂 Rumor', partial: '🔍 Parcial', revealed: '💡 Revelado', resolved: '✅ Resolvido' };
const STATUS_COLORS: Record<string, string> = {
  hidden: 'bg-gray-500/20 text-gray-400', rumor: 'bg-yellow-500/20 text-yellow-400', partial: 'bg-orange-500/20 text-orange-400',
  revealed: 'bg-[var(--color-accent-emerald)]/20 text-[var(--color-accent-emerald)]', resolved: 'bg-[var(--color-accent-blue)]/20 text-[var(--color-accent-blue)]',
};

export function SecretList({ campaign }: { campaign: string }) {
  const [secrets, setSecrets] = useState<any[]>([]);
  const [title, setTitle] = useState('');
  const [content, setContent] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [toast, setToast] = useState('');

  const showToast = (msg: string) => { setToast(msg); setTimeout(() => setToast(''), 2500); };

  const load = async () => {
    setLoading(true);
    try { setSecrets(await api.getSecrets(campaign)); }
    catch (e: any) { setError(e.message); }
    finally { setLoading(false); }
  };

  useEffect(() => { load(); }, [campaign]);

  const create = async () => {
    if (!title.trim()) { setError('Título é obrigatório.'); return; }
    setError('');
    try {
      await api.createSecret(campaign, { title, content });
      setTitle(''); setContent(''); load();
      showToast('Segredo criado!');
    } catch (e: any) { setError(e.message); }
  };

  const changeStatus = async (id: number, status: string) => {
    try { await api.updateSecret(campaign, id, { status }); load(); showToast(`Status → ${STATUS_LABELS[status]}`); }
    catch (e: any) { setError(e.message); }
  };

  const deleteSecret = async (id: number) => {
    if (!confirm('Excluir este segredo?')) return;
    try { await api.deleteSecret(campaign, id); load(); showToast('Segredo excluído.'); }
    catch (e: any) { setError(e.message); }
  };

  return (
    <div>
      {toast && <div className="fixed top-4 right-4 z-50 px-4 py-2 bg-[var(--color-accent-emerald)] text-black text-sm font-semibold rounded-lg shadow-lg animate-pulse">✓ {toast}</div>}

      <h2 className="font-[family-name:var(--font-heading)] text-xl text-[var(--color-accent-gold)] font-bold mb-4">🔒 Segredos</h2>

      {error && <div className="mb-4 p-3 bg-red-500/10 border border-red-500/30 rounded-lg text-red-400 text-sm">⚠️ {error}</div>}

      <div className="bg-[var(--color-bg-card)] p-4 rounded-lg border border-[var(--color-border)] mb-4 space-y-3">
        <input value={title} onChange={e => setTitle(e.target.value)} placeholder="Título do segredo *"
          className="w-full p-2 bg-[var(--color-bg-primary)] border border-[var(--color-border)] rounded text-sm text-[var(--color-text-primary)] outline-none focus:border-[var(--color-accent-gold)]"
          onKeyDown={e => e.key === 'Enter' && create()} />
        <textarea value={content} onChange={e => setContent(e.target.value)} placeholder="Conteúdo..."
          className="w-full p-2 h-20 bg-[var(--color-bg-primary)] border border-[var(--color-border)] rounded text-sm text-[var(--color-text-primary)] outline-none resize-y focus:border-[var(--color-accent-gold)]" />
        <button onClick={create} className="px-4 py-2 bg-[var(--color-accent-gold)] text-black text-sm rounded font-semibold hover:brightness-110 transition cursor-pointer">+ Criar Segredo</button>
      </div>

      {loading ? (
        <div className="text-[var(--color-text-secondary)] animate-pulse">Carregando...</div>
      ) : secrets.length === 0 ? (
        <div className="text-center py-8 text-[var(--color-text-secondary)]">
          <div className="text-3xl mb-2">🔒</div>
          <p className="text-sm">Nenhum segredo ainda. Adicione informações ocultas dos jogadores!</p>
        </div>
      ) : (
        <div className="space-y-2">
          {secrets.map(s => (
            <div key={s.id} className="bg-[var(--color-bg-card)] p-4 rounded-lg border border-[var(--color-border)]">
              <div className="flex items-center justify-between mb-2">
                <h3 className="font-semibold">{s.title}</h3>
                <div className="flex items-center gap-2">
                  <span className={`px-2 py-0.5 rounded text-xs ${STATUS_COLORS[s.status] || ''}`}>{STATUS_LABELS[s.status]}</span>
                  <button onClick={() => deleteSecret(s.id)} className="text-red-400 text-xs hover:text-red-300 transition cursor-pointer">✕</button>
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
