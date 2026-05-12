const BASE = '/api';

async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${url}`, {
    headers: { 'Content-Type': 'application/json', ...options?.headers },
    ...options,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || res.statusText);
  }
  return res.json();
}

export const api = {
  // Campaigns
  getCampaigns: () => request<any[]>('/campaigns'),
  createCampaign: (data: any) => request<any>('/campaigns', { method: 'POST', body: JSON.stringify(data) }),
  getCampaign: (id: string) => request<any>(`/campaigns/${id}`),
  deleteCampaign: (id: string) => request<any>(`/campaigns/${id}`, { method: 'DELETE' }),

  // Notes
  getNotes: (c: string) => request<any[]>(`/campaigns/${c}/notes`),
  createNote: (c: string, data: any) => request<any>(`/campaigns/${c}/notes`, { method: 'POST', body: JSON.stringify(data) }),
  getNote: (c: string, id: number) => request<any>(`/campaigns/${c}/notes/${id}`),
  updateNote: (c: string, id: number, data: any) => request<any>(`/campaigns/${c}/notes/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteNote: (c: string, id: number) => request<any>(`/campaigns/${c}/notes/${id}`, { method: 'DELETE' }),
  getBacklinks: (c: string, id: number) => request<any[]>(`/campaigns/${c}/notes/${id}/backlinks`),

  // Map Pins
  getPins: (c: string) => request<any[]>(`/campaigns/${c}/maps/pins`),
  createPin: (c: string, data: any) => request<any>(`/campaigns/${c}/maps/pins`, { method: 'POST', body: JSON.stringify(data) }),
  updatePin: (c: string, id: number, data: any) => request<any>(`/campaigns/${c}/maps/pins/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deletePin: (c: string, id: number) => request<any>(`/campaigns/${c}/maps/pins/${id}`, { method: 'DELETE' }),

  // Sessions
  getSessions: (c: string) => request<any[]>(`/campaigns/${c}/sessions`),
  createSession: (c: string, data: any) => request<any>(`/campaigns/${c}/sessions`, { method: 'POST', body: JSON.stringify(data) }),
  updateSession: (c: string, id: number, data: any) => request<any>(`/campaigns/${c}/sessions/${id}`, { method: 'PUT', body: JSON.stringify(data) }),

  // Dice
  rollDice: (c: string, data: any) => request<any>(`/campaigns/${c}/dice/roll`, { method: 'POST', body: JSON.stringify(data) }),
  getDiceHistory: (c: string) => request<any[]>(`/campaigns/${c}/dice/history`),

  // Secrets
  getSecrets: (c: string) => request<any[]>(`/campaigns/${c}/secrets`),
  createSecret: (c: string, data: any) => request<any>(`/campaigns/${c}/secrets`, { method: 'POST', body: JSON.stringify(data) }),
  updateSecret: (c: string, id: number, data: any) => request<any>(`/campaigns/${c}/secrets/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteSecret: (c: string, id: number) => request<any>(`/campaigns/${c}/secrets/${id}`, { method: 'DELETE' }),

  // Scenes
  getScenes: (c: string) => request<any[]>(`/campaigns/${c}/scenes`),
  createScene: (c: string, data: any) => request<any>(`/campaigns/${c}/scenes`, { method: 'POST', body: JSON.stringify(data) }),
  updateScene: (c: string, id: number, data: any) => request<any>(`/campaigns/${c}/scenes/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteScene: (c: string, id: number) => request<any>(`/campaigns/${c}/scenes/${id}`, { method: 'DELETE' }),

  // Tables
  getTables: (c: string) => request<any[]>(`/campaigns/${c}/tables`),
  createTable: (c: string, data: any) => request<any>(`/campaigns/${c}/tables`, { method: 'POST', body: JSON.stringify(data) }),
  rollTable: (c: string, id: number) => request<any>(`/campaigns/${c}/tables/${id}/roll`, { method: 'POST' }),
  deleteTable: (c: string, id: number) => request<any>(`/campaigns/${c}/tables/${id}`, { method: 'DELETE' }),

  // Phase 1.2: Advanced Sessions
  getActiveSession: (c: string) => request<any>(`/campaigns/${c}/sessions/active`),
  activateSession: (c: string, id: number) => request<any>(`/campaigns/${c}/sessions/${id}/activate`, { method: 'POST' }),
  completeSession: (c: string, id: number) => request<any>(`/campaigns/${c}/sessions/${id}/complete`, { method: 'POST' }),
  
  // Quick Notes
  getQuickNotes: (c: string, sid: number) => request<any[]>(`/campaigns/${c}/sessions/${sid}/quick-notes`),
  createQuickNote: (c: string, sid: number, data: any) => request<any>(`/campaigns/${c}/sessions/${sid}/quick-notes`, { method: 'POST', body: JSON.stringify(data) }),
  deleteQuickNote: (c: string, sid: number, id: number) => request<any>(`/campaigns/${c}/sessions/${sid}/quick-notes/${id}`, { method: 'DELETE' }),

  // Event Log
  getEvents: (c: string, limit: number = 50) => request<any[]>(`/campaigns/${c}/event-log?limit=${limit}`),
  createEvent: (c: string, data: any) => request<any>(`/campaigns/${c}/event-log`, { method: 'POST', body: JSON.stringify(data) }),

  // Threat Clocks
  getThreatClocks: (c: string) => request<any[]>(`/campaigns/${c}/threat-clocks`),
  createThreatClock: (c: string, data: any) => request<any>(`/campaigns/${c}/threat-clocks`, { method: 'POST', body: JSON.stringify(data) }),
  advanceThreatClock: (c: string, id: number) => request<any>(`/campaigns/${c}/threat-clocks/${id}/advance`, { method: 'POST' }),
  reduceThreatClock: (c: string, id: number) => request<any>(`/campaigns/${c}/threat-clocks/${id}/reduce`, { method: 'POST' }),
  updateThreatClock: (c: string, id: number, data: any) => request<any>(`/campaigns/${c}/threat-clocks/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteThreatClock: (c: string, id: number) => request<any>(`/campaigns/${c}/threat-clocks/${id}`, { method: 'DELETE' }),

  // Factions & Reputation
  getFactions: (c: string) => request<any[]>(`/campaigns/${c}/factions`),
  createFaction: (c: string, data: any) => request<any>(`/campaigns/${c}/factions`, { method: 'POST', body: JSON.stringify(data) }),
  updateFaction: (c: string, id: number, data: any) => request<any>(`/campaigns/${c}/factions/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteFaction: (c: string, id: number) => request<any>(`/campaigns/${c}/factions/${id}`, { method: 'DELETE' }),
  getReputations: (c: string) => request<any[]>(`/campaigns/${c}/factions/reputations`),
  updateReputation: (c: string, id: number, data: any) => request<any>(`/campaigns/${c}/factions/${id}/reputation`, { method: 'PUT', body: JSON.stringify(data) }),

  // Phase 1.3
  search: (c: string, query: string) => request<any[]>(`/campaigns/${c}/search?q=${encodeURIComponent(query)}`),
  transformQuickNote: (c: string, sid: number, id: number) => request<any>(`/campaigns/${c}/sessions/${sid}/quick-notes/${id}/transform`, { method: 'POST' }),
};
