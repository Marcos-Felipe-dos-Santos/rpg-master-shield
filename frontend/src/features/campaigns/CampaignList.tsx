import { useState, useEffect } from 'react';
import { api } from '../../lib/api';
import type { Campaign } from '../../types';

export function CampaignList({ onSelect }: { onSelect: (slug: string) => void }) {
  const [campaigns, setCampaigns] = useState<Campaign[]>([]);
  const [name, setName] = useState('');
  const [desc, setDesc] = useState('');
  const [showForm, setShowForm] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [saving, setSaving] = useState(false);

  const load = async () => {
    setLoading(true);
    setError('');
    try {
      const data = await api.getCampaigns();
      setCampaigns(data);
    } catch (e: any) {
      setError('Erro ao carregar campanhas: ' + e.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(); }, []);

  const create = async () => {
    if (!name.trim()) { setError('Nome da campanha é obrigatório.'); return; }
    setSaving(true);
    setError('');
    try {
      await api.createCampaign({ name, description: desc });
      setName(''); setDesc(''); setShowForm(false);
      load();
    } catch (e: any) {
      setError('Erro ao criar campanha: ' + e.message);
    } finally {
      setSaving(false);
    }
  };

  const deleteCampaign = async (slug: string) => {
    if (!confirm(`Excluir campanha "${slug}"? Esta ação é irreversível.`)) return;
    try {
      await api.deleteCampaign(slug);
      load();
    } catch (e: any) {
      setError('Erro ao excluir: ' + e.message);
    }
  };

  return (
    <div className="min-h-screen flex flex-col items-center justify-center p-8">
      <h1 className="font-[family-name:var(--font-heading)] text-4xl font-bold text-[var(--color-accent-gold)] mb-2">⚔️ RPG Master Shield</h1>
      <p className="text-[var(--color-text-secondary)] mb-8">Escudo do Mestre — Organize suas campanhas</p>

      {error && (
        <div className="w-full max-w-xl mb-4 p-3 bg-red-500/10 border border-red-500/30 rounded-lg text-red-400 text-sm">
          ⚠️ {error}
        </div>
      )}

      {loading ? (
        <div className="text-[var(--color-text-secondary)] animate-pulse">Carregando campanhas...</div>
      ) : (
        <div className="w-full max-w-xl space-y-3 mb-8">
          {campaigns.map(c => (
            <div key={c.slug} className="flex items-center gap-2">
              <button onClick={() => onSelect(c.slug)}
                className="flex-1 text-left p-4 bg-[var(--color-bg-card)] rounded-lg border border-[var(--color-border)] hover:border-[var(--color-accent-gold)] hover:bg-[var(--color-bg-hover)] transition-all duration-200 cursor-pointer">
                <div className="font-semibold text-lg">{c.name}</div>
                <div className="text-sm text-[var(--color-text-secondary)]">{c.system} • {c.description || 'Sem descrição'}</div>
              </button>
              <button onClick={() => deleteCampaign(c.slug)} title="Excluir campanha"
                className="px-3 py-3 text-red-400/60 hover:text-red-400 hover:bg-red-500/10 rounded-lg border border-transparent hover:border-red-500/30 transition cursor-pointer">
                🗑️
              </button>
            </div>
          ))}
          {campaigns.length === 0 && (
            <div className="text-center py-8">
              <div className="text-4xl mb-3">🏰</div>
              <p className="text-[var(--color-text-secondary)]">Nenhuma campanha criada ainda.</p>
              <p className="text-sm text-[var(--color-text-secondary)]">Crie sua primeira campanha para começar!</p>
            </div>
          )}
        </div>
      )}

      {!showForm ? (
        <button onClick={() => setShowForm(true)}
          className="px-6 py-3 bg-[var(--color-accent-gold)] text-black font-semibold rounded-lg hover:brightness-110 transition cursor-pointer">
          + Nova Campanha
        </button>
      ) : (
        <div className="w-full max-w-xl bg-[var(--color-bg-card)] p-6 rounded-lg border border-[var(--color-border)] space-y-4">
          <h3 className="text-sm font-semibold text-[var(--color-accent-gold)]">Nova Campanha</h3>
          <div>
            <input value={name} onChange={e => setName(e.target.value)} placeholder="Nome da campanha *"
              className="w-full p-3 bg-[var(--color-bg-primary)] border border-[var(--color-border)] rounded text-[var(--color-text-primary)] focus:border-[var(--color-accent-gold)] outline-none"
              onKeyDown={e => e.key === 'Enter' && create()} />
            {!name.trim() && name !== '' && <span className="text-red-400 text-xs mt-1">Nome é obrigatório</span>}
          </div>
          <input value={desc} onChange={e => setDesc(e.target.value)} placeholder="Descrição (opcional)"
            className="w-full p-3 bg-[var(--color-bg-primary)] border border-[var(--color-border)] rounded text-[var(--color-text-primary)] focus:border-[var(--color-accent-gold)] outline-none" />
          <div className="flex gap-3">
            <button onClick={create} disabled={saving}
              className="px-4 py-2 bg-[var(--color-accent-gold)] text-black font-semibold rounded hover:brightness-110 transition cursor-pointer disabled:opacity-50">
              {saving ? 'Criando...' : 'Criar'}
            </button>
            <button onClick={() => { setShowForm(false); setError(''); }}
              className="px-4 py-2 border border-[var(--color-border)] rounded text-[var(--color-text-secondary)] hover:bg-[var(--color-bg-hover)] transition cursor-pointer">
              Cancelar
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
