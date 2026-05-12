import { useState, useEffect } from 'react';
import { api } from '../../lib/api';

export function QuickTables({ campaign }: { campaign: string }) {
  const [tables, setTables] = useState<any[]>([]);
  const [name, setName] = useState('');
  const [entries, setEntries] = useState('');
  const [rollResult, setRollResult] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [toast, setToast] = useState('');

  const showToast = (msg: string) => { setToast(msg); setTimeout(() => setToast(''), 2500); };

  const load = async () => {
    setLoading(true);
    try { setTables(await api.getTables(campaign)); }
    catch (e: any) { setError(e.message); }
    finally { setLoading(false); }
  };
  useEffect(() => { load(); }, [campaign]);

  const create = async () => {
    if (!name.trim()) { setError('Nome é obrigatório.'); return; }
    if (!entries.trim()) { setError('Adicione ao menos uma entrada.'); return; }
    setError('');
    const lines = entries.split('\n').filter(l => l.trim());
    const parsed = lines.map((text, i) => ({ min_val: i + 1, max_val: i + 1, text: text.trim(), weight: 1 }));
    try {
      await api.createTable(campaign, { name, entries: parsed });
      setName(''); setEntries(''); load();
      showToast('Tabela criada!');
    } catch (e: any) { setError(e.message); }
  };

  const rollTable = async (id: number) => {
    try { setRollResult(await api.rollTable(campaign, id)); }
    catch (e: any) { setError(e.message); }
  };

  return (
    <div>
      {toast && <div className="fixed top-4 right-4 z-50 px-4 py-2 bg-[var(--color-accent-emerald)] text-black text-sm font-semibold rounded-lg shadow-lg animate-pulse">✓ {toast}</div>}
      <h2 className="font-[family-name:var(--font-heading)] text-xl text-[var(--color-accent-gold)] font-bold mb-4">📊 Tabelas Rápidas</h2>
      {error && <div className="mb-4 p-3 bg-red-500/10 border border-red-500/30 rounded-lg text-red-400 text-sm">⚠️ {error}</div>}

      <div className="bg-[var(--color-bg-card)] p-4 rounded-lg border border-[var(--color-border)] mb-6 space-y-3">
        <input value={name} onChange={e => setName(e.target.value)} placeholder="Nome da tabela *"
          className="w-full p-2 bg-[var(--color-bg-primary)] border border-[var(--color-border)] rounded text-sm text-[var(--color-text-primary)] outline-none focus:border-[var(--color-accent-gold)]" />
        <textarea value={entries} onChange={e => setEntries(e.target.value)}
          placeholder={"Uma entrada por linha:\nUm guarda faz uma pergunta\nUm mercador oferece informação\nNada acontece"}
          className="w-full p-2 h-28 bg-[var(--color-bg-primary)] border border-[var(--color-border)] rounded text-sm text-[var(--color-text-primary)] font-mono outline-none resize-y focus:border-[var(--color-accent-gold)]" />
        <button onClick={create} className="px-4 py-2 bg-[var(--color-accent-gold)] text-black text-sm rounded font-semibold hover:brightness-110 transition cursor-pointer">+ Criar Tabela</button>
      </div>

      {rollResult && (
        <div className="bg-[var(--color-bg-card)] p-4 rounded-lg border border-[var(--color-accent-gold)] mb-4 text-center">
          <div className="text-xs text-[var(--color-text-secondary)] mb-1">🎲 {rollResult.table_name}</div>
          <div className="text-lg font-semibold text-[var(--color-accent-gold)]">{rollResult.result?.text}</div>
        </div>
      )}

      {loading ? (
        <div className="text-[var(--color-text-secondary)] animate-pulse">Carregando...</div>
      ) : tables.length === 0 ? (
        <div className="text-center py-8 text-[var(--color-text-secondary)]"><div className="text-3xl mb-2">📊</div><p className="text-sm">Nenhuma tabela criada ainda.</p></div>
      ) : (
        <div className="space-y-3">
          {tables.map(t => (
            <div key={t.id} className="bg-[var(--color-bg-card)] p-4 rounded-lg border border-[var(--color-border)]">
              <div className="flex items-center justify-between mb-3">
                <h3 className="font-semibold">{t.name}</h3>
                <div className="flex gap-2">
                  <button onClick={() => rollTable(t.id)} className="px-3 py-1 bg-[var(--color-accent-gold)] text-black text-sm rounded font-semibold hover:brightness-110 transition cursor-pointer">🎲 Rolar</button>
                  <button onClick={() => { if (confirm('Excluir tabela?')) api.deleteTable(campaign, t.id).then(load); }} className="px-2 py-1 text-xs border border-red-500/30 text-red-400 rounded hover:bg-red-500/10 transition cursor-pointer">✕</button>
                </div>
              </div>
              <div className="space-y-1">
                {t.entries?.map((e: any, i: number) => (
                  <div key={e.id || i} className="text-sm text-[var(--color-text-secondary)] px-2 py-1 bg-[var(--color-bg-primary)] rounded">
                    <span className="text-[var(--color-accent-gold)] mr-2">{i + 1}.</span>{e.text}
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
