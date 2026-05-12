import { useState, useEffect } from 'react';
import { NoteList } from '../notes/NoteList';
import { MapView } from '../map/MapView';
import { SessionPanel } from '../session/SessionPanel';
import { DiceRoller } from '../dice/DiceRoller';
import { SecretList } from '../secrets/SecretList';
import { SceneList } from '../scenes/SceneList';
import { QuickTables } from '../tables/QuickTables';
import { CommandPalette } from '../search/CommandPalette';
import { KeyboardShortcuts } from '../../components/KeyboardShortcuts';

const TABS = [
  { id: 'notes', label: '📝 Notas', icon: '📝' },
  { id: 'map', label: '🗺️ Mapa', icon: '🗺️' },
  { id: 'session', label: '🎭 Sessão', icon: '🎭' },
  { id: 'dice', label: '🎲 Dados', icon: '🎲' },
  { id: 'secrets', label: '🔒 Segredos', icon: '🔒' },
  { id: 'scenes', label: '🎬 Cenas', icon: '🎬' },
  { id: 'tables', label: '📊 Tabelas', icon: '📊' },
] as const;

type Tab = typeof TABS[number]['id'];

export function CampaignDashboard({ slug, onBack }: { slug: string; onBack: () => void }) {
  const [tab, setTab] = useState<Tab | string>('notes');
  const [showPalette, setShowPalette] = useState(false);

  useEffect(() => {
    const handleNav = (e: any) => {
      if (e.detail.tab) setTab(e.detail.tab);
    };
    window.addEventListener('NAVIGATE', handleNav);
    return () => window.removeEventListener('NAVIGATE', handleNav);
  }, []);

  return (
    <div className="min-h-screen flex relative">
      <KeyboardShortcuts shortcuts={[
        { key: 'k', ctrlKey: true, action: () => setShowPalette(true) },
        { key: 'd', ctrlKey: true, shiftKey: true, action: () => setTab('dice') },
        { key: 's', ctrlKey: true, shiftKey: true, action: () => setTab('session') },
      ]} />
      {showPalette && <CommandPalette campaign={slug} onClose={() => setShowPalette(false)} />}
      {/* Sidebar */}
      <aside className="w-56 bg-[var(--color-bg-secondary)] border-r border-[var(--color-border)] p-4 flex flex-col shrink-0 z-10">
        <button onClick={onBack} className="text-[var(--color-text-secondary)] hover:text-[var(--color-accent-gold)] mb-4 text-sm transition cursor-pointer">
          ← Campanhas
        </button>
        <h2 className="font-[family-name:var(--font-heading)] text-[var(--color-accent-gold)] text-lg font-bold mb-6 truncate">{slug}</h2>
        <nav className="space-y-1 flex-1">
          {TABS.map(t => (
            <button key={t.id} onClick={() => setTab(t.id)}
              className={`w-full text-left px-3 py-2 rounded text-sm transition cursor-pointer ${tab === t.id ? 'bg-[var(--color-accent-gold)]/15 text-[var(--color-accent-gold)] font-semibold' : 'text-[var(--color-text-secondary)] hover:bg-[var(--color-bg-hover)] hover:text-[var(--color-text-primary)]'}`}>
              {t.label}
            </button>
          ))}
        </nav>
      </aside>

      {/* Content */}
      <main className="flex-1 p-6 overflow-auto">
        {tab === 'notes' && <NoteList campaign={slug} />}
        {tab === 'map' && <MapView campaign={slug} />}
        {tab === 'session' && <SessionPanel campaign={slug} />}
        {tab === 'dice' && <DiceRoller campaign={slug} />}
        {tab === 'secrets' && <SecretList campaign={slug} />}
        {tab === 'scenes' && <SceneList campaign={slug} />}
        {tab === 'tables' && <QuickTables campaign={slug} />}
        {tab === 'factions' && <SessionPanel campaign={slug} />}
        {tab === 'threat-clocks' && <SessionPanel campaign={slug} />}
      </main>
    </div>
  );
}
