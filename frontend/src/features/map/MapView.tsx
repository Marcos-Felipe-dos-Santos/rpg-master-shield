import { useState, useEffect, useRef } from 'react';
import { api } from '../../lib/api';
import type { CampaignMap, MapPin } from '../../types';

const ALLOWED_TYPES = new Set(['image/png', 'image/jpeg', 'image/webp', 'image/svg+xml']);
const MAX_SIZE = 20 * 1024 * 1024;

export function MapView({ campaign }: { campaign: string }) {
  const [activeMap, setActiveMap] = useState<CampaignMap | null>(null);
  const [maps, setMaps] = useState<CampaignMap[]>([]);
  const [pins, setPins] = useState<MapPin[]>([]);
  const [name, setName] = useState('');
  const [pinType, setPinType] = useState('location');
  const [showHidden, setShowHidden] = useState(true);
  const [clickPos, setClickPos] = useState<{ x: number; y: number } | null>(null);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState('');
  const [toast, setToast] = useState('');
  const fileInputRef = useRef<HTMLInputElement>(null);

  const showToast = (msg: string) => { setToast(msg); setTimeout(() => setToast(''), 2500); };

  const load = async () => {
    setLoading(true);
    try {
      const [map, allMaps] = await Promise.all([api.getActiveMap(campaign), api.listMaps(campaign)]);
      setActiveMap(map);
      setMaps(allMaps);
      setPins(await api.getPins(campaign, map?.id ?? undefined));
    } catch (e: any) { setError(e.message); }
    finally { setLoading(false); }
  };

  const switchMap = async (mapId: number) => {
    try {
      const activated = await api.activateMap(campaign, mapId);
      setActiveMap(activated);
      setPins(await api.getPins(campaign, activated.id));
    } catch (e: any) { setError(e.message); }
  };

  useEffect(() => { load(); }, [campaign]);

  const hasRealImage = activeMap && activeMap.image_path !== 'default';

  const handleClick = (e: React.MouseEvent<HTMLDivElement>) => {
    if (!hasRealImage) return;
    const rect = e.currentTarget.getBoundingClientRect();
    const x = Math.max(0, Math.min(1, (e.clientX - rect.left) / rect.width));
    const y = Math.max(0, Math.min(1, (e.clientY - rect.top) / rect.height));
    setClickPos({ x, y });
    setError('');
  };

  const createPin = async () => {
    if (!name.trim()) { setError('Nome do pin é obrigatório.'); return; }
    if (!clickPos) { setError('Clique no mapa para definir a posição.'); return; }
    if (!activeMap) { setError('Nenhum mapa ativo.'); return; }
    try {
      await api.createPin(campaign, { name, x: clickPos.x, y: clickPos.y, pin_type: pinType, map_id: activeMap.id });
      setName(''); setClickPos(null); load();
      showToast('Pin criado!');
    } catch (e: any) { setError(e.message); }
  };

  const toggleVisibility = async (pin: MapPin) => {
    try { await api.updatePin(campaign, pin.id, { visible: !pin.visible }); load(); }
    catch (e: any) { setError(e.message); }
  };

  const deletePin = async (id: number) => {
    if (!confirm('Excluir este pin?')) return;
    try { await api.deletePin(campaign, id); load(); showToast('Pin excluído.'); }
    catch (e: any) { setError(e.message); }
  };

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    if (!ALLOWED_TYPES.has(file.type)) { setError('Tipo não permitido. Use PNG, JPG, WEBP ou SVG.'); return; }
    if (file.size > MAX_SIZE) { setError('Arquivo muito grande (máximo 20MB).'); return; }
    setError('');
    setUploading(true);
    try {
      const { filename } = await api.uploadMapImage(campaign, file);
      const created = await api.createMap(campaign, {
        name: file.name, image_path: filename, original_filename: file.name, mime_type: file.type,
      });
      const activated = await api.activateMap(campaign, created.id);
      const newPins = await api.getPins(campaign, activated.id);
      setActiveMap(activated);
      setPins(newPins);
      showToast('Mapa carregado!');
    } catch (e: any) { setError(e.message); }
    finally { setUploading(false); if (fileInputRef.current) fileInputRef.current.value = ''; }
  };

  const filtered = showHidden ? pins : pins.filter(p => p.visible);

  const pinColors: Record<string, string> = {
    location: '#d4a853', city: '#3498db', dungeon: '#8b2252', npc: '#2ecc71', quest: '#e67e22',
  };

  return (
    <div>
      {toast && (
        <div className="fixed top-4 right-4 z-50 px-4 py-2 bg-[var(--color-accent-emerald)] text-black text-sm font-semibold rounded-lg shadow-lg animate-pulse">
          ✓ {toast}
        </div>
      )}

      <div className="flex items-center justify-between mb-4">
        <h2 className="font-[family-name:var(--font-heading)] text-xl text-[var(--color-accent-gold)] font-bold">🗺️ Mapa</h2>
        <div className="flex items-center gap-3">
          {maps.length > 1 && (
            <select
              value={activeMap?.id ?? ''}
              onChange={e => switchMap(Number(e.target.value))}
              className="px-2 py-1 text-xs bg-[var(--color-bg-primary)] border border-[var(--color-border)] rounded text-[var(--color-text-primary)] outline-none cursor-pointer"
            >
              {maps.map(m => (
                <option key={m.id} value={m.id}>{m.original_filename ?? m.name}</option>
              ))}
            </select>
          )}
          {hasRealImage && (
            <label className="flex items-center gap-2 text-sm text-[var(--color-text-secondary)] cursor-pointer">
              <input type="checkbox" checked={showHidden} onChange={e => setShowHidden(e.target.checked)} className="accent-[var(--color-accent-gold)]" />
              Mostrar ocultos
            </label>
          )}
          <button
            onClick={() => fileInputRef.current?.click()}
            disabled={uploading}
            className="px-3 py-1 text-xs border border-[var(--color-border)] rounded text-[var(--color-text-secondary)] hover:bg-[var(--color-bg-hover)] transition cursor-pointer disabled:opacity-50"
          >
            {uploading ? 'Enviando...' : hasRealImage ? 'Trocar mapa' : 'Carregar imagem'}
          </button>
          <input ref={fileInputRef} type="file" accept=".png,.jpg,.jpeg,.webp,.svg" className="hidden" onChange={handleFileChange} />
        </div>
      </div>

      {error && (
        <div className="mb-4 p-3 bg-red-500/10 border border-red-500/30 rounded-lg text-red-400 text-sm">⚠️ {error}</div>
      )}

      {loading ? (
        <div className="text-[var(--color-text-secondary)] animate-pulse">Carregando mapa...</div>
      ) : !hasRealImage ? (
        <div className="flex flex-col items-center justify-center gap-4 p-12 bg-[var(--color-bg-card)] rounded-lg border border-dashed border-[var(--color-border)]">
          <div className="text-4xl">🗺️</div>
          <p className="text-[var(--color-text-secondary)] text-sm text-center">
            Nenhuma imagem de mapa carregada.<br />
            Clique em <strong>Carregar imagem</strong> para começar.
          </p>
          <button
            onClick={() => fileInputRef.current?.click()}
            disabled={uploading}
            className="px-4 py-2 bg-[var(--color-accent-gold)] text-black text-sm font-semibold rounded hover:brightness-110 transition cursor-pointer disabled:opacity-50"
          >
            {uploading ? 'Enviando...' : 'Carregar imagem de mapa'}
          </button>
          <p className="text-xs text-[var(--color-text-secondary)]">PNG, JPG, WEBP, SVG · máx. 20MB</p>
        </div>
      ) : (
        <div className="flex gap-6">
          {/* Pin container — abraça a imagem para que % de coords sejam exatos */}
          <div className="flex-shrink-0">
            <div
              className="relative inline-block cursor-crosshair rounded-lg overflow-hidden border border-[var(--color-border)]"
              onClick={handleClick}
            >
              <img
                src={api.getMapImageUrl(campaign, activeMap.image_path)}
                alt={activeMap.name}
                className="block max-w-[600px] max-h-[400px] h-auto"
                draggable={false}
              />
              {filtered.map(pin => (
                <div
                  key={pin.id}
                  className="absolute -translate-x-1/2 -translate-y-1/2 group"
                  style={{ left: `${pin.x * 100}%`, top: `${pin.y * 100}%` }}
                >
                  <div
                    className="w-4 h-4 rounded-full border-2 border-white shadow-lg transition-transform hover:scale-150 cursor-pointer"
                    style={{ backgroundColor: pinColors[pin.pin_type] || '#d4a853', opacity: pin.visible ? 1 : 0.4 }}
                    title={pin.name}
                  />
                  <div className="absolute left-1/2 -translate-x-1/2 top-5 bg-black/90 px-2 py-1 rounded text-xs whitespace-nowrap opacity-0 group-hover:opacity-100 transition pointer-events-none z-10">
                    {pin.name} ({pin.pin_type})
                  </div>
                </div>
              ))}
              {clickPos && (
                <div
                  className="absolute w-6 h-6 -translate-x-1/2 -translate-y-1/2 border-2 border-[var(--color-accent-gold)] rounded-full animate-pulse pointer-events-none"
                  style={{ left: `${clickPos.x * 100}%`, top: `${clickPos.y * 100}%` }}
                />
              )}
              <div className="absolute top-2 left-2 text-xs text-[var(--color-text-secondary)] bg-black/50 px-2 py-1 rounded pointer-events-none">
                Clique para posicionar um pin
              </div>
            </div>
          </div>

          {/* Formulário e lista de pins */}
          <div className="flex-1 space-y-4">
            {clickPos ? (
              <div className="bg-[var(--color-bg-card)] p-4 rounded-lg border border-[var(--color-border)] space-y-3">
                <h3 className="text-sm font-semibold text-[var(--color-accent-gold)]">Novo pin</h3>
                <input
                  value={name}
                  onChange={e => setName(e.target.value)}
                  placeholder="Nome do pin *"
                  className="w-full p-2 bg-[var(--color-bg-primary)] border border-[var(--color-border)] rounded text-sm text-[var(--color-text-primary)] outline-none focus:border-[var(--color-accent-gold)]"
                  onKeyDown={e => e.key === 'Enter' && createPin()}
                />
                <select
                  value={pinType}
                  onChange={e => setPinType(e.target.value)}
                  className="w-full p-2 bg-[var(--color-bg-primary)] border border-[var(--color-border)] rounded text-sm text-[var(--color-text-primary)] outline-none"
                >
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
                      {p.name}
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
