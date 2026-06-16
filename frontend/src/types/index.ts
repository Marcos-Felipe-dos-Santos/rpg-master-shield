export interface Campaign {
  name: string; slug: string; description: string; system: string; created_at: string; updated_at: string;
}
export interface Note {
  id: number; title: string; slug: string; category: string; tags: string[]; content: string; links: string[]; created_at: string; updated_at: string;
}
export interface CampaignMap {
  id: number; name: string; image_path: string; original_filename: string | null; mime_type: string | null; width: number | null; height: number | null; is_active: boolean; created_at: string; updated_at: string;
}
export interface MapPin {
  id: number; name: string; x: number; y: number; pin_type: string; visible: boolean; linked_note_id: number | null; description: string; map_id: number | null;
}
export interface GameSession {
  id: number; number: number; title: string; date: string | null; summary: string; notes: string; status: string;
}
export interface Secret {
  id: number; title: string; content: string; status: string; linked_note_id: number | null;
}
export interface Scene {
  id: number; title: string; content: string; location: string; status: string; session_id: number | null;
}
export interface DiceRoll {
  id: number; expression: string; mode: string; rolls: number[]; modifier: number; total: number; details: any;
}
export interface QuickTable {
  id: number; name: string; description: string; dice_expression: string | null; entries: TableEntry[];
}
export interface TableEntry {
  id: number; min_val: number; max_val: number; text: string; weight: number;
}
