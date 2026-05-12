import { useState, useEffect } from 'react';
import { api } from '../../lib/api';
import { ThreatClockList } from './ThreatClockList';
import { FactionList } from './FactionList';
import { EventLogView } from './EventLogView';
import { QuickNoteForm } from './QuickNoteForm';

export function SessionPanel({ campaign }: { campaign: string }) {
  const [sessions, setSessions] = useState<any[]>([]);
  const [activeSession, setActiveSession] = useState<any>(null);
  const [title, setTitle] = useState('');
  const [secrets, setSecrets] = useState<any[]>([]);
  const [scenes, setScenes] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [toast, setToast] = useState('');
  const [refreshLog, setRefreshLog] = useState(0);

  const showToast = (msg: string) => { setToast(msg); setTimeout(() => setToast(''), 2500); };
  const triggerLogRefresh = () => setRefreshLog(prev => prev + 1);

  const load = async () => {
    setLoading(true);
    try {
      const [s, sec, sc] = await Promise.all([
        api.getSessions(campaign),
        api.getSecrets(campaign).catch(() => []),
        api.getScenes(campaign).catch(() => []),
      ]);
      setSessions(s);
      setActiveSession(s.find((x: any) => x.status === 'active') || null);
      setSecrets(sec.filter((x: any) => x.status !== 'resolved'));
      setScenes(sc.filter((x: any) => x.status === 'prepared'));
    } catch (e: any) { setError(e.message); }
    finally { setLoading(false); }
  };

  useEffect(() => { load(); }, [campaign]);

  const create = async () => {
    if (!title.trim()) { setError('Título é obrigatório.'); return; }
    setError('');
    try {
      await api.createSession(campaign, { title, number: sessions.length + 1 });
      setTitle(''); load();
      showToast('Sessão criada!');
    } catch (e: any) { setError(e.message); }
  };

  const activate = async (id: number) => {
    try { 
      await api.activateSession(campaign, id); 
      load();
      triggerLogRefresh();
    } catch (e: any) { setError(e.message); }
  };

  const complete = async (id: number) => {
    try { 
      await api.completeSession(campaign, id); 
      load(); 
      triggerLogRefresh();
    } catch (e: any) { setError(e.message); }
  };

  if (loading) return <div className="text-[var(--color-text-secondary)] animate-pulse">Carregando painel de sessão...</div>;

  // Se houver sessão ativa, renderiza o Dungeon Master Screen (3 colunas)
  if (activeSession) {
    return (
      <div className="h-full flex flex-col">
        {toast && <div className="fixed top-4 right-4 z-50 px-4 py-2 bg-[var(--color-accent-emerald)] text-black text-sm font-semibold rounded-lg shadow-lg animate-pulse">✓ {toast}</div>}
        
        {/* Header Compacto */}
        <div className="flex justify-between items-center mb-3 bg-[var(--color-bg-card)] border border-[var(--color-accent-gold)]/50 p-2 px-3 rounded-lg shrink-0">
          <div className="flex items-center gap-3">
            <div className="text-[10px] bg-[var(--color-accent-gold)]/20 text-[var(--color-accent-gold)] px-2 py-0.5 rounded uppercase tracking-wider font-bold">Ativa</div>
            <h2 className="text-lg font-bold">#{activeSession.number} {activeSession.title}</h2>
          </div>
          <button onClick={() => complete(activeSession.id)} className="px-3 py-1.5 bg-[var(--color-accent-emerald)] text-black font-bold text-xs rounded hover:brightness-110 cursor-pointer transition">
            ✓ Concluir
          </button>
        </div>

        {/* 3 Columns Layout */}
        <div className="flex-1 grid grid-cols-3 gap-2 min-h-0">
          
          {/* Esquerda: Contexto */}
          <div className="flex flex-col gap-2 overflow-hidden">
            {/* Cenas */}
            {scenes.length > 0 && (
              <div className="bg-[var(--color-bg-card)] border border-[var(--color-border)] rounded-lg p-2 shrink-0">
                <h3 className="font-bold text-[var(--color-accent-emerald)] text-xs mb-1">🎬 Cenas ({scenes.length})</h3>
                <div className="space-y-0.5">
                  {scenes.slice(0, 3).map(sc => (
                    <div key={sc.id} className="text-xs truncate">• {sc.title}</div>
                  ))}
                  {scenes.length > 3 && <div className="text-[10px] text-[var(--color-text-secondary)]">+{scenes.length - 3} mais</div>}
                </div>
              </div>
            )}
            
            {/* Quick Notes Form & List */}
            <div className="flex-1 overflow-hidden min-h-0">
              <QuickNoteForm campaign={campaign} sessionId={activeSession.id} onNoteAdded={triggerLogRefresh} />
            </div>
          </div>

          {/* Centro: Acontecendo Agora */}
          <div className="flex flex-col gap-2 overflow-hidden min-h-0">
             {/* Segredos */}
             {secrets.length > 0 && (
              <div className="bg-[var(--color-bg-card)] border border-[var(--color-border)] rounded-lg p-2 shrink-0">
                <h3 className="font-bold text-[var(--color-accent-crimson)] text-xs mb-1">👁️ Segredos ({secrets.length})</h3>
                <div className="space-y-0.5 max-h-[80px] overflow-y-auto pr-1">
                  {secrets.map(sec => (
                    <div key={sec.id} className="text-xs truncate" title={sec.content}>• {sec.title || sec.content}</div>
                  ))}
                </div>
              </div>
            )}

            {/* Event Log */}
            <div className="flex-1 overflow-hidden min-h-0">
              <EventLogView campaign={campaign} sessionId={activeSession.id} refreshFlag={refreshLog} />
            </div>
          </div>

          {/* Direita: Controle do Mundo */}
          <div className="flex flex-col gap-2 overflow-y-auto pr-1 min-h-0">
            {/* Ações Rápidas */}
            <div className="bg-[var(--color-bg-card)] border border-[var(--color-border)] rounded-lg p-2 shrink-0">
               <h3 className="font-bold text-[var(--color-text-secondary)] text-[10px] mb-1.5 uppercase tracking-wider">Ações Rápidas</h3>
               <div className="grid grid-cols-2 gap-1">
                 <button className="p-1 bg-[var(--color-bg-secondary)] border border-[var(--color-border)] rounded text-xs hover:border-[var(--color-accent-gold)] hover:text-[var(--color-accent-gold)] cursor-pointer transition" onClick={() => window.dispatchEvent(new CustomEvent('NAVIGATE', { detail: { tab: 'dice' } }))}>🎲 Dados</button>
                 <button className="p-1 bg-[var(--color-bg-secondary)] border border-[var(--color-border)] rounded text-xs hover:border-[var(--color-accent-emerald)] hover:text-[var(--color-accent-emerald)] cursor-pointer transition" onClick={() => window.dispatchEvent(new CustomEvent('NAVIGATE', { detail: { tab: 'tables' } }))}>📋 Tabelas</button>
                 <button className="p-1 bg-[var(--color-bg-secondary)] border border-[var(--color-border)] rounded text-xs hover:border-[var(--color-accent-blue)] hover:text-[var(--color-accent-blue)] cursor-pointer transition" onClick={() => window.dispatchEvent(new CustomEvent('NAVIGATE', { detail: { tab: 'notes' } }))}>📝 Notas</button>
                 <button className="p-1 bg-[var(--color-bg-secondary)] border border-[var(--color-border)] rounded text-xs hover:border-[var(--color-accent-crimson)] hover:text-[var(--color-accent-crimson)] cursor-pointer transition" onClick={() => window.dispatchEvent(new CustomEvent('NAVIGATE', { detail: { tab: 'map' } }))}>🗺️ Mapa</button>
               </div>
            </div>

            <ThreatClockList campaign={campaign} onAction={triggerLogRefresh} />
            <FactionList campaign={campaign} onAction={triggerLogRefresh} />
          </div>

        </div>
      </div>
    );
  }

  // Fallback: Gerenciamento de Sessões (quando não há sessão ativa)
  return (
    <div>
      {toast && <div className="fixed top-4 right-4 z-50 px-4 py-2 bg-[var(--color-accent-emerald)] text-black text-sm font-semibold rounded-lg shadow-lg animate-pulse">✓ {toast}</div>}

      <h2 className="font-[family-name:var(--font-heading)] text-xl text-[var(--color-accent-gold)] font-bold mb-4">🎭 Painel de Sessões</h2>

      {error && <div className="mb-4 p-3 bg-red-500/10 border border-red-500/30 rounded-lg text-red-400 text-sm">⚠️ {error}</div>}

      <div className="flex gap-2 mb-6">
        <input value={title} onChange={e => setTitle(e.target.value)} placeholder="Título da nova sessão... *"
          className="flex-1 p-2 bg-[var(--color-bg-primary)] border border-[var(--color-border)] rounded text-sm text-[var(--color-text-primary)] outline-none focus:border-[var(--color-accent-gold)]"
          onKeyDown={e => e.key === 'Enter' && create()} />
        <button onClick={create} className="px-4 py-2 bg-[var(--color-accent-gold)] text-black text-sm rounded font-semibold hover:brightness-110 cursor-pointer">Planejar</button>
      </div>

      {sessions.length === 0 ? (
        <div className="text-center py-8 text-[var(--color-text-secondary)] border border-dashed border-[var(--color-border)] rounded-lg">
          <div className="text-3xl mb-2">🎭</div>
          <p className="text-sm">Nenhuma sessão encontrada. Crie e inicie sua primeira sessão!</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {sessions.map(s => {
            let statusStyle = "border-[var(--color-border)] text-[var(--color-text-secondary)]";
            if (s.status === 'completed') statusStyle = "border-[var(--color-accent-emerald)]/30 text-[var(--color-accent-emerald)]";
            if (s.status === 'planned') statusStyle = "border-[var(--color-accent-blue)]/30 text-[var(--color-accent-blue)]";
            
            return (
              <div key={s.id} className={`flex flex-col justify-between p-4 bg-[var(--color-bg-card)] rounded-lg border ${statusStyle}`}>
                <div className="mb-4">
                  <div className="text-xs uppercase font-bold opacity-70 mb-1">{s.status}</div>
                  <div className="font-bold text-lg text-[var(--color-text-primary)]">#{s.number} {s.title}</div>
                </div>
                <div>
                  {s.status === 'planned' && (
                    <button onClick={() => activate(s.id)} className="w-full py-2 bg-[var(--color-accent-gold)] text-black text-sm font-bold rounded hover:brightness-110 cursor-pointer">
                      ▶ Iniciar Sessão
                    </button>
                  )}
                  {s.status === 'completed' && (
                    <button onClick={() => activate(s.id)} className="w-full py-2 bg-[var(--color-bg-secondary)] text-[var(--color-text-primary)] border border-[var(--color-border)] text-sm font-bold rounded hover:bg-[var(--color-bg-hover)] cursor-pointer">
                      Reabrir Sessão
                    </button>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
