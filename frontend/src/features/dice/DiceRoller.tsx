import { useState, useEffect } from 'react';
import { api } from '../../lib/api';

const QUICK_DICE = ['d4', 'd6', 'd8', 'd10', 'd12', 'd20', 'd100'];

export function DiceRoller({ campaign }: { campaign: string }) {
  const [expr, setExpr] = useState('d20');
  const [mode, setMode] = useState('normal');
  const [result, setResult] = useState<any>(null);
  const [history, setHistory] = useState<any[]>([]);
  const [rolling, setRolling] = useState(false);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);

  const loadHistory = async () => {
    setLoading(true);
    try { setHistory(await api.getDiceHistory(campaign)); }
    catch (e: any) { setError(e.message); }
    finally { setLoading(false); }
  };

  useEffect(() => { loadHistory(); }, [campaign]);

  const roll = async (expression?: string) => {
    const e = (expression || expr).trim();
    if (!e) { setError('Digite uma expressão de dados.'); return; }
    setRolling(true); setError('');
    try {
      const r = await api.rollDice(campaign, { expression: e, mode });
      setResult(r);
      loadHistory();
    } catch (err: any) {
      setError(err.message || 'Expressão de dados inválida.');
      setResult(null);
    }
    setTimeout(() => setRolling(false), 300);
  };

  return (
    <div>
      <h2 className="font-[family-name:var(--font-heading)] text-xl text-[var(--color-accent-gold)] font-bold mb-4">🎲 Rolador de Dados</h2>

      {error && (
        <div className="mb-4 p-3 bg-red-500/10 border border-red-500/30 rounded-lg text-red-400 text-sm">
          ⚠️ {error}
        </div>
      )}

      {/* Input */}
      <div className="flex gap-2 mb-4">
        <input value={expr} onChange={e => { setExpr(e.target.value); setError(''); }} placeholder="Ex: 2d6+3"
          onKeyDown={e => e.key === 'Enter' && roll()}
          className="flex-1 p-3 bg-[var(--color-bg-primary)] border border-[var(--color-border)] rounded text-lg text-[var(--color-text-primary)] font-mono outline-none focus:border-[var(--color-accent-gold)]" />
        <select value={mode} onChange={e => setMode(e.target.value)}
          className="p-3 bg-[var(--color-bg-primary)] border border-[var(--color-border)] rounded text-sm text-[var(--color-text-primary)] outline-none">
          <option value="normal">Normal</option>
          <option value="advantage">Vantagem</option>
          <option value="disadvantage">Desvantagem</option>
        </select>
        <button onClick={() => roll()} disabled={rolling}
          className={`px-6 py-3 bg-[var(--color-accent-gold)] text-black font-bold rounded text-lg hover:brightness-110 transition cursor-pointer disabled:opacity-50 ${rolling ? 'animate-bounce' : ''}`}>
          🎲 Rolar
        </button>
      </div>

      {/* Quick buttons */}
      <div className="flex gap-2 mb-6 flex-wrap">
        {QUICK_DICE.map(d => (
          <button key={d} onClick={() => { setExpr(d); roll(d); }}
            className="px-3 py-2 bg-[var(--color-bg-card)] border border-[var(--color-border)] rounded text-sm hover:border-[var(--color-accent-gold)] hover:text-[var(--color-accent-gold)] transition cursor-pointer">
            {d}
          </button>
        ))}
        <button onClick={() => { setExpr('1d20+5'); roll('1d20+5'); }}
          className="px-3 py-2 bg-[var(--color-bg-card)] border border-[var(--color-border)] rounded text-sm hover:border-[var(--color-accent-gold)] hover:text-[var(--color-accent-gold)] transition cursor-pointer">
          1d20+5
        </button>
        <button onClick={() => { setExpr('2d6+3'); roll('2d6+3'); }}
          className="px-3 py-2 bg-[var(--color-bg-card)] border border-[var(--color-border)] rounded text-sm hover:border-[var(--color-accent-gold)] hover:text-[var(--color-accent-gold)] transition cursor-pointer">
          2d6+3
        </button>
      </div>

      {/* Result */}
      {result && (
        <div className={`bg-[var(--color-bg-card)] p-6 rounded-lg border border-[var(--color-accent-gold)] mb-6 text-center ${rolling ? 'animate-pulse' : ''}`}>
          <div className="text-5xl font-bold text-[var(--color-accent-gold)] font-[family-name:var(--font-heading)]">{result.total}</div>
          <div className="text-sm text-[var(--color-text-secondary)] mt-2">
            {result.expression} ({result.mode}) → [{result.rolls?.join(', ')}]{result.modifier ? ` ${result.modifier > 0 ? '+' : ''}${result.modifier}` : ''}
          </div>
          {result.details && (
            <div className="text-xs text-[var(--color-text-secondary)] mt-1">
              Roll 1: [{result.details.roll1?.join(', ')}] | Roll 2: [{result.details.roll2?.join(', ')}] → Escolhido: {result.details.chosen}
            </div>
          )}
        </div>
      )}

      {/* History */}
      <h3 className="text-sm font-semibold text-[var(--color-text-secondary)] mb-2">Histórico</h3>
      {loading ? (
        <div className="text-sm text-[var(--color-text-secondary)] animate-pulse">Carregando...</div>
      ) : history.length === 0 ? (
        <div className="text-center py-6 text-[var(--color-text-secondary)] text-sm">
          <div className="text-2xl mb-1">🎲</div>
          Nenhuma rolagem ainda. Role os dados!
        </div>
      ) : (
        <div className="space-y-1 max-h-60 overflow-y-auto">
          {history.map(h => (
            <div key={h.id} className="flex justify-between items-center px-3 py-2 bg-[var(--color-bg-card)] rounded text-sm border border-[var(--color-border)]">
              <span className="font-mono">{h.expression} ({h.mode})</span>
              <span className="font-bold text-[var(--color-accent-gold)]">{h.total}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
