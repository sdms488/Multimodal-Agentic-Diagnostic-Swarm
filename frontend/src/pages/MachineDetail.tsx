import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { ArrowLeft, Wrench, Calendar, Gauge, Thermometer, AlertTriangle, MapPin } from 'lucide-react';
import { getMachineById, getDiagnosisHistoryByMachine, getMaintenanceHistoryByMachine } from '../services/api';
import { StatusBadge } from '../components/StatusBadge';
import { HealthRing } from '../components/HealthRing';
import { LoadingSkeleton } from '../components/LoadingSkeleton';
import { ErrorState } from '../components/ErrorState';
import { Button } from '../components/ui/button';

export default function MachineDetail() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [machine, setMachine] = useState<Record<string, unknown> | null>(null);
  const [diagnoses, setDiagnoses] = useState<Record<string, unknown>[]>([]);
  const [history, setHistory] = useState<Record<string, unknown>[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<'overview' | 'diagnosis' | 'history'>('overview');

  useEffect(() => {
    if (!id) return;
    setLoading(true);
    Promise.all([
      getMachineById(id),
      getDiagnosisHistoryByMachine(id).catch(() => []),
      getMaintenanceHistoryByMachine(id).catch(() => []),
    ])
      .then(([m, d, h]) => {
        setMachine(m);
        setDiagnoses(d);
        setHistory(h);
      })
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) return <LoadingSkeleton type="card" count={3} />;
  if (!machine) return <ErrorState title="Machine not found" description="The requested machine does not exist." />;

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <Button variant="ghost" size="icon" onClick={() => navigate(-1)}>
          <ArrowLeft size={18} />
        </Button>
        <div className="flex-1">
          <div className="flex items-center gap-3">
            <h1 className="text-2xl font-bold text-foreground">{machine.name as string}</h1>
            <StatusBadge status={machine.status as string} />
          </div>
          <p className="text-sm text-muted-foreground">
            {machine.manufacturer as string} · {machine.model as string} · {machine.department as string}
          </p>
        </div>
        <HealthRing score={machine.healthScore as number} size={80} strokeWidth={6} />
      </div>

      <div className="flex gap-2 border-b border-border">
        {(['overview', 'diagnosis', 'history'] as const).map((tab) => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            className={`px-4 py-2 text-sm font-medium capitalize transition-colors ${
              activeTab === tab
                ? 'border-b-2 border-primary text-primary'
                : 'text-muted-foreground hover:text-foreground'
            }`}
          >
            {tab}
          </button>
        ))}
      </div>

      {activeTab === 'overview' && (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {[
            { label: 'Location', value: (machine.location as string) || '—', icon: MapPin },
            { label: 'Operating Hours', value: `${machine.operatingHours} hrs`, icon: Gauge },
            { label: 'Temperature', value: `${machine.temperature}°C`, icon: Thermometer },
            { label: 'Next Maintenance', value: machine.nextMaintenance as string || '—', icon: Calendar },
          ].map((stat) => (
            <div key={stat.label} className="rounded-xl border border-border bg-card p-4 shadow-sm">
              <div className="text-xs text-muted-foreground">{stat.label}</div>
              <div className="mt-1 text-lg font-semibold text-foreground">{stat.value}</div>
            </div>
          ))}
          {Boolean((machine as Record<string, unknown>).currentFault) && (
            <div className="sm:col-span-2 lg:col-span-4 rounded-xl border border-critical/30 bg-critical/5 p-4">
              <div className="flex items-center gap-2 text-sm text-critical">
                <AlertTriangle size={16} />
                <span className="font-semibold">Current Fault:</span>
                <span>{machine.currentFault as string}</span>
              </div>
            </div>
          )}
        </div>
      )}

      {activeTab === 'diagnosis' && (
        <div className="rounded-xl border border-border bg-card p-5 shadow-sm">
          <h3 className="text-sm font-semibold text-foreground">Diagnosis History</h3>
          {diagnoses.length === 0 ? (
            <p className="mt-3 text-sm text-muted-foreground">No diagnosis history found.</p>
          ) : (
            <div className="mt-4 space-y-3">
              {diagnoses.map((d) => (
                <div key={d.id as string} className="flex items-center justify-between rounded-lg border border-border p-3">
                  <div>
                    <div className="text-sm font-medium text-foreground">{(d.diagnosis as string) || 'Diagnosis'}</div>
                    <div className="text-xs text-muted-foreground">{(d.date as string) || ''}</div>
                  </div>
                  <StatusBadge status={(d.severity as string) || 'Pending'} size="sm" />
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {activeTab === 'history' && (
        <div className="rounded-xl border border-border bg-card p-5 shadow-sm">
          <h3 className="text-sm font-semibold text-foreground">Maintenance History</h3>
          {history.length === 0 ? (
            <p className="mt-3 text-sm text-muted-foreground">No maintenance history found.</p>
          ) : (
            <div className="mt-4 divide-y divide-border">
              {history.map((h) => (
                <div key={h.id as string} className="py-3">
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-medium text-foreground">{h.type as string}</span>
                    <span className="text-xs text-muted-foreground">{(h.date as string) || ''}</span>
                  </div>
                  <p className="mt-1 text-xs text-muted-foreground">{h.description as string}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
