import { useState, useEffect, useRef } from 'react';
import { api } from '../../lib/api';

export function MapView({ campaign }: { campaign: string }) {
  const [pins, setPins] = useState<any[]>([]);
  const [name, setName] = useState('');
  const [pinType, setPinType] = useState('location');
  const [showHidden, setShowHidden] = useState(true);
  const [clickPos, setClickPos] = useState<{ x: number; y: number } | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [toast, setToast] = useState('');
  const canvasRef = useRef<HTMLDivElement>(null);

  const showToast = (msg: string) => { setToast(msg); setTimeout(() => setToast(''), 2500); };

  const load = async () => {
    setLoading(true);
    try { setPins(await api.getPins(campaign)); }
    catch (e: any) { setError(e.message); }
    finally { setLoading(false); }
  };

  useEffect(() => { load(); }, [campaign]);

  const handleClick = (e: React.MouseEvent<HTMLDivElement>) => {
    const rect = e.currentTarget.getBoundingClientRect();
    setClickPos({ x: Math.round(e.clientX - rect.left), y: Math.round(e.clientY - rect.top) });
    setError('');
  };

  const createPin = async () => {
    if (!name.trim()) { setError('Nome do pin é obrigatório.'); return; }
    if (!clickPos) { setError('Clique no mapa para definir a posição.'); return; }
    try {
      await api.createPin(campaign, { name, x: clickPos.x, y: clickPos.y, pin_type: pinType });
      setName(''); setClickPos(null); load();
      showToast('Pin criado!');
    } catch (e: any) { setError(e.message); }
  };

  const toggleVisibility = async (pin: any) => {
    try { await api.updatePin(campaign, pin.id, { visible: !pin.visible }); load(); }
    catch (e: any) { setError(e.message); }
  };

  const deletePin = async (id: number) => {
    if (!confirm('Excluir este pin?')) return;
    try { await api.deletePin(campaign, id); load(); showToast('Pin excluído.'); }
    catch (e: any) { setError(e.message); }
  };

  const filtered = showHidden ? pins : pins.filter(p => p.visible);

  const pinColors: Record<string, string> = {
    location: '#d4a853', city: '#3498db', dungeon: '#8b2252', npc: '#2ecc71', quest: '#e67e22',
  };

  return (
    <div>
      {toast && <div className="fixed top-4 right-4 z-50 px-4 py-2 bg-[var(--color-accent-emerald)] text-black text-sm font-semibold rounded-lg shadow-lg animate-pulse">✓ {toast}</div>}

      <div className="flex items-center justify-between mb-4">
        <h2 className="font-[family-name:var(--font-heading)] text-xl text-[var(--color-accent-gold)] font-bold">🗺️ Mapa</h2>
        <label className="flex items-center gap-2 text-sm text-[var(--color-text-secondary)] cursor-pointer">
          <input type="checkbox" checked={showHidden} onChange={e => setShowHidden(e.target.checked)} className="accent-[var(--color-accent-gold)]" />
          Mostrar ocultos
        </label>
      </div>

      {error && <div className="mb-4 p-3 bg-red-500/10 border border-red-500/30 rounded-lg text-red-400 text-sm">⚠️ {error}</div>}

      {loading ? (
        <div className="text-[var(--color-text-secondary)] animate-pulse">Carregando mapa...</div>
      ) : (
        <div className="flex gap-6">
          {/* Map canvas */}
          <div ref={canvasRef} onClick={handleClick}
            className="relative w-[600px] h-[400px] bg-[var(--color-bg-card)] rounded-lg border border-[var(--color-border)] cursor-crosshair overflow-hidden"
            style={{ backgroundImage: 'radial-gradient(circle, var(--color-border) 1px, transparent 1px)', backgroundSize: '20px 20px' }}>
            <div className="absolute top-2 left-2 text-xs text-[var(--color-text-secondary)] bg-black/50 px-2 py-1 rounded">Clique para posicionar um pin</div>
            {filtered.map(pin => (
              <div key={pin.id} className="absolute -translate-x-1/2 -translate-y-1/2 group" style={{ left: pin.x, top: pin.y }}>
                <div className="w-4 h-4 rounded-full border-2 border-white shadow-lg transition-transform hover:scale-150 cursor-pointer"
                  style={{ backgroundColor: pinColors[pin.pin_type] || '#d4a853', opacity: pin.visible ? 1 : 0.4 }}
                  title={pin.name} />
                <div className="absolute left-1/2 -translate-x-1/2 top-5 bg-black/90 px-2 py-1 rounded text-xs whitespace-nowrap opacity-0 group-hover:opacity-100 transition pointer-events-none z-10">
                  {pin.name} ({pin.pin_type})
                </div>
              </div>
            ))}
            {clickPos && <div className="absolute w-6 h-6 -translate-x-1/2 -translate-y-1/2 border-2 border-[var(--color-accent-gold)] rounded-full animate-pulse" style={{ left: clickPos.x, top: clickPos.y }} />}
          </div>

          {/* Pin form + list */}
          <div className="flex-1 space-y-4">
            {clickPos ? (
              <div className="bg-[var(--color-bg-card)] p-4 rounded-lg border border-[var(--color-border)] space-y-3">
                <h3 className="text-sm font-semibold text-[var(--color-accent-gold)]">Novo pin em ({clickPos.x}, {clickPos.y})</h3>
                <input value={name} onChange={e => setName(e.target.value)} placeholder="Nome do pin *"
                  className="w-full p-2 bg-[var(--color-bg-primary)] border border-[var(--color-border)] rounded text-sm text-[var(--color-text-primary)] outline-none focus:border-[var(--color-accent-gold)]"
                  onKeyDown={e => e.key === 'Enter' && createPin()} />
                <select value={pinType} onChange={e => setPinType(e.target.value)}
                  className="w-full p-2 bg-[var(--color-bg-primary)] border border-[var(--color-border)] rounded text-sm text-[var(--color-text-primary)] outline-none">
                  <option value="location">📍 Localização</option>
                  <option value="city">🏰 Cidade</option>
                  <option value="dungeon">⚔️ Dungeon</option>
                  <option value="npc">👤 NPC</option>
                  <option value="quest">❗ Quest</option>
                </select>
                <div className="flex gap-2">
                  <button onClick={createPin} className="px-3 py-1 bg-[var(--color-accent-gold)] text-black text-sm rounded font-semibold hover:brightness-110 transition cursor-pointer">Criar</button>
                  <button onClick={() => setClickPos(null)} className="px-3 py-1 border border-[var(--color-border)] text-sm rounded text-[var(--color-text-secondary)] hover:bg-[var(--color-bg-hover)] transition cursor-pointer">Cancelar</button>
                </div>
              </div>
            ) : (
              <div className="bg-[var(--color-bg-card)] p-4 rounded-lg border border-dashed border-[var(--color-border)] text-center text-[var(--color-text-secondary)] text-sm">
                📍 Clique no mapa para adicionar um pin
              </div>
            )}

            {pins.length === 0 ? (
              <div className="text-center py-4 text-[var(--color-text-secondary)] text-sm">
                <div className="text-2xl mb-1">🗺️</div>
                Nenhum pin criado ainda.
              </div>
            ) : (
              <div className="space-y-1 max-h-60 overflow-y-auto">
                {pins.map(p => (
                  <div key={p.id} className="flex items-center justify-between px-3 py-2 bg-[var(--color-bg-card)] rounded text-sm border border-[var(--color-border)]">
                    <span style={{ opacity: p.visible ? 1 : 0.5 }}>
                      <span className="inline-block w-2 h-2 rounded-full mr-2" style={{ backgroundColor: pinColors[p.pin_type] || '#d4a853' }} />
                      {p.name} <span className="text-[var(--color-text-secondary)]">({p.x}, {p.y})</span>
                    </span>
                    <div className="flex gap-1">
                      <button onClick={() => toggleVisibility(p)} className="px-2 py-0.5 text-xs rounded border border-[var(--color-border)] hover:bg-[var(--color-bg-hover)] transition cursor-pointer">{p.visible ? '👁' : '👁‍🗨'}</button>
                      <button onClick={() => deletePin(p.id)} className="px-2 py-0.5 text-xs rounded border border-red-500/30 text-red-400 hover:bg-red-500/10 transition cursor-pointer">✕</button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
