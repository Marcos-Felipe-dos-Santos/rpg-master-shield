import { useEffect } from 'react';

type KeyboardShortcutConfig = {
  key: string;
  ctrlKey?: boolean;
  shiftKey?: boolean;
  action: (e: KeyboardEvent) => void;
};

export function KeyboardShortcuts({ shortcuts }: { shortcuts: KeyboardShortcutConfig[] }) {
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      shortcuts.forEach(({ key, ctrlKey, shiftKey, action }) => {
        if (
          e.key.toLowerCase() === key.toLowerCase() &&
          !!e.ctrlKey === !!ctrlKey &&
          !!e.shiftKey === !!shiftKey
        ) {
          e.preventDefault();
          action(e);
        }
      });
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [shortcuts]);

  return null;
}
