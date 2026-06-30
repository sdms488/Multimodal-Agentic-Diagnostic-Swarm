import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Plus, Search, Server, MapPin } from 'lucide-react';
import { getMachines } from '../services/api';
import { StatusBadge } from '../components/StatusBadge';
import { HealthRing } from '../components/HealthRing';
import { LoadingSkeleton } from '../components/LoadingSkeleton';
import { EmptyState } from '../components/EmptyState';
import { ErrorState } from '../components/ErrorState';
import { MachineCard } from '../components/MachineCard';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';

const TABS = ['All', 'Healthy', 'Warning', 'Critical'] as const;

export default function Machines() {
  const [machines, setMachines] = useState<{ id: string; name: string; status: string; healthScore: number; manufacturer: string; model: string; department: string; location: string; currentFault?: string | null; rul: number; failureProbability: number; temperature: number }[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);
  const [activeTab, setActiveTab] = useState<string>('All');
  const [search, setSearch] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    setLoading(true);
    setError(false);
    getMachines()
      .then(setMachines)
      .catch(() => setError(true))
      .finally(() => setLoading(false));
  }, []);

  const filtered = machines.filter((m) => {
    const matchTab = activeTab === 'All' || m.status === activeTab;
    const matchSearch = !search.trim() ||
      m.name.toLowerCase().includes(search.toLowerCase()) ||
      m.id.toLowerCase().includes(search.toLowerCase()) ||
      m.department.toLowerCase().includes(search.toLowerCase());
    return matchTab && matchSearch;
  });

  const counts = TABS.reduce((acc, t) => {
    acc[t] = t === 'All' ? machines.length : machines.filter((m) => m.status === t).length;
    return acc;
  }, {} as Record<string, number>);

  if (loading) return <LoadingSkeleton type="card" count={8} />;
  if (error) return <ErrorState title="Failed to load machines" description="Could not reach the FastAPI backend." onRetry={() => window.location.reload()} />;

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-foreground">Machine Fleet</h1>
          <p className="text-sm text-muted-foreground">{machines.length} industrial assets being monitored</p>
        </div>
        <Button size="sm" onClick={() => navigate('/machines/new')}>
          <Plus size={16} /> Register Machine
        </Button>
      </div>

      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex flex-wrap gap-2">
          {TABS.map((t) => (
            <button
              key={t}
              onClick={() => setActiveTab(t)}
              className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition-colors ${
                activeTab === t
                  ? 'bg-primary text-primary-foreground'
                  : 'bg-secondary text-muted-foreground hover:bg-secondary/80'
              }`}
            >
              {t} <span className="ml-1 opacity-70">({counts[t]})</span>
            </button>
          ))}
        </div>
        <div className="relative">
          <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-muted-foreground" />
          <Input
            placeholder="Search machines..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="pl-9 w-64"
          />
        </div>
      </div>

      {filtered.length === 0 ? (
        <EmptyState
          title="No machines found"
          description="Try adjusting the filter or search query."
          icon={<Server size={32} />}
          action={<Button size="sm" onClick={() => navigate('/machines/new')}>Register First Machine</Button>}
        />
      ) : (
        <motion.div
          className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3"
          initial="hidden"
          animate="show"
          variants={{ show: { transition: { staggerChildren: 0.05 } } }}
        >
          {filtered.map((m) => (
            <MachineCard key={m.id} machine={m} />
          ))}
        </motion.div>
      )}
    </div>
  );
}
