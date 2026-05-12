import { useState } from 'react';
import './index.css';
import { CampaignList } from './features/campaigns/CampaignList';
import { CampaignDashboard } from './features/campaigns/CampaignDashboard';

export default function App() {
  const [campaignSlug, setCampaignSlug] = useState<string | null>(null);

  if (!campaignSlug) {
    return <CampaignList onSelect={setCampaignSlug} />;
  }

  return <CampaignDashboard slug={campaignSlug} onBack={() => setCampaignSlug(null)} />;
}
