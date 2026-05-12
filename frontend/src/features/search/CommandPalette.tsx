import { useState, useEffect, useRef } from 'react';
import { api } from '../../lib/api';

type Result = {
  type: string;
  id: string;
  title: string;
  subtitle: string;
  target: string;
};

export function CommandPalette({ campaign, onClose }: { campaign: string; onClose: () => void }) {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<Result[]>([]);
  const [loading, setLoading] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    inputRef.current?.focus();
  }, []);

  useEffect(() => {
    if (query.trim().length < 2) {
      setResults([]);
      setLoading(false);
      return;
    }
    setLoading(true);
    const delay = setTimeout(async () => {
      try {
        const data = await api.search(campaign, query);
        setResults(data);
      } catch (e) {
        console.error(e);
      } finally {
        setLoading(false);
      }
    }, 300);
    return () => clearTimeout(delay);
  }, [query, campaign]);

  const handleAction = (tab: string) => {
    window.dispatchEvent(new CustomEvent('NAVIGATE', { detail: { tab } }));
    onClose();
  };

  const handleSelectResult = (result: Result) => {
    // result.target -> e.g., /notes/123 -> tab is "notes", id is "123"
    const parts = result.target.split('/').filter(Boolean);
    const tab = parts[0]; // e.g., "notes", "factions"
    const id = parts[1];
    
    // Dispatch general navigation
    window.dispatchEvent(new CustomEvent('NAVIGATE', { detail: { tab, id: Number(id) } }));
    onClose();
  };

  const commands = [
    { label: '📝 Criar Nota', action: () => handleAction('notes') },
    { label: '🎭 Abrir Sessão', action: () => handleAction('session') },
    { label: '🎲 Rolar Dado', action: () => handleAction('dice') },
    { label: '🗺️ Abrir Mapa', action: () => handleAction('map') },
    { label: '📊 Abrir Tabelas', action: () => handleAction('tables') },
    { label: '🔒 Criar Segredo', action: () => handleAction('secrets') },
    { label: '🎬 Criar Cena', action: () => handleAction('scenes') },
    { label: '👥 Criar Facção', action: () => handleAction('factions') },
  ];

  return (
    <div className="fixed inset-0 bg-black/60 backdrop-blur-sm z-50 flex items-start justify-center pt-[20vh]" onClick={onClose}>
      <div className="bg-[var(--color-bg-primary)] w-full max-w-xl rounded-lg shadow-2xl border border-[var(--color-border)] overflow-hidden" onClick={e => e.stopPropagation()}>
        <div className="p-4 border-b border-[var(--color-border)] flex items-center">
          <span className="text-[var(--color-text-secondary)] mr-3">🔍</span>
          <input
            ref={inputRef}
            type="text"
            value={query}
            onChange={e => setQuery(e.target.value)}
            placeholder="Buscar notas, sessões, segredos... (ou escolha um comando)"
            className="w-full bg-transparent outline-none text-[var(--color-text-primary)] placeholder-[var(--color-text-secondary)]"
            onKeyDown={e => {
              if (e.key === 'Escape') onClose();
            }}
          />
        </div>
        
        <div className="max-h-96 overflow-y-auto p-2">
          {query.length >= 2 ? (
            loading ? (
              <div className="p-4 text-center text-sm text-[var(--color-text-secondary)]">Buscando...</div>
            ) : results.length > 0 ? (
              <div className="space-y-1">
                <div className="px-3 py-1 text-xs font-semibold text-[var(--color-text-secondary)] uppercase tracking-wider">Resultados</div>
                {results.map(r => (
                  <button
                    key={`${r.type}-${r.id}`}
                    onClick={() => handleSelectResult(r)}
                    className="w-full text-left px-3 py-2 rounded text-sm hover:bg-[var(--color-bg-hover)] transition flex justify-between items-center cursor-pointer"
                  >
                    <span>{r.title}</span>
                    <span className="text-xs text-[var(--color-text-secondary)] bg-[var(--color-bg-tertiary)] px-2 py-0.5 rounded">{r.type} • {r.subtitle}</span>
                  </button>
                ))}
              </div>
            ) : (
              <div className="p-4 text-center text-sm text-[var(--color-text-secondary)]">Nenhum resultado encontrado.</div>
            )
          ) : (
            <div className="space-y-1">
              <div className="px-3 py-1 text-xs font-semibold text-[var(--color-text-secondary)] uppercase tracking-wider">Ações Rápidas</div>
              <div className="grid grid-cols-2 gap-1">
                {commands.map(cmd => (
                  <button
                    key={cmd.label}
                    onClick={cmd.action}
                    className="w-full text-left px-3 py-2 rounded text-sm hover:bg-[var(--color-bg-hover)] transition cursor-pointer text-[var(--color-text-secondary)] hover:text-[var(--color-text-primary)]"
                  >
                    {cmd.label}
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
