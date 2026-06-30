import { useParams } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { useMachines, useDiagnosisHistory, useMaintenanceHistory } from '../hooks/queries';
import { StatCard } from '../components/StatCard';
import { StatusBadge } from '../components/StatusBadge';
import { LoadingSkeleton } from '../components/LoadingSkeleton';
import { ErrorState } from '../components/ErrorState';
import { EmptyState } from '../components/EmptyState';
import { Activity, Wrench, ClipboardList, TrendingUp, ArrowLeft } from 'lucide-react';
import { Link } from 'react-router-dom';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from 'recharts';

export default function MachineHistory() {
  const { id } = useParams<{ id: string }>();
  const { data: machines, isLoading: machinesLoading } = useMachines();
  const machine = machines?.find((m) => m.id === id);

  const {
    data: diagnosisHistoryRaw,
    isLoading: diagLoading,
    error: diagError,
    refetch: refetchDiag,
  } = useDiagnosisHistory(id);

  const diagnosisHistory = (diagnosisHistoryRaw ?? []) as Record<string, unknown>[];

  const {
    data: maintenanceHistory,
    isLoading: maintLoading,
    error: maintError,
    refetch: refetchMaint,
  } = useMaintenanceHistory(id);

  if (machinesLoading || diagLoading || maintLoading) {
    return <LoadingSkeleton type="table" count={3} />;
  }

  if (!machine) {
    return <ErrorState title="Machine not found" description="The requested machine does not exist." onRetry={() => window.location.reload()} />;
  }

  const diagnosisCount = diagnosisHistory?.length ?? 0;
  const maintenanceCount = maintenanceHistory?.length ?? 0;
  const avgConfidence =
    diagnosisHistory && diagnosisHistory.length > 0
      ? Math.round(
          diagnosisHistory.reduce(
            (sum, d) => sum + (Number((d as Record<string, unknown>).confidence) || 0),
            0
          ) / diagnosisHistory.length
        )
      : 0;

  const chartData = (diagnosisHistory ?? []).slice(0, 10).map((d) => ({
    date: new Date((d as Record<string, unknown>).created_at as string).toLocaleDateString(),
    confidence: Number((d as Record<string, unknown>).confidence || 0),
    severity: (d as Record<string, unknown>).severity as string,
  }));

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <Link
            to="/machines"
            className="rounded-lg p-2 text-muted-foreground hover:bg-secondary hover:text-foreground"
          >
            <ArrowLeft size={20} />
          </Link>
          <div>
            <h1 className="text-2xl font-bold text-foreground">{machine.name}</h1>
            <p className="text-sm text-muted-foreground">
              {machine.equipment_type} • {machine.manufacturer} • {machine.location}
            </p>
          </div>
        </div>
      </div>

      {/* Stat Cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard
          label="Diagnoses"
          value={diagnosisCount}
          icon={<ClipboardList size={20} />}
          accentColor="blue"
        />
        <StatCard
          label="Maintenance Records"
          value={maintenanceCount}
          icon={<Wrench size={20} />}
          accentColor="mint"
        />
        <StatCard
          label="Avg Confidence"
          value={`${avgConfidence}%`}
          icon={<Activity size={20} />}
          accentColor="lavender"
        />
        <StatCard
          label="Health Score"
          value={`${machine.healthScore}%`}
          icon={<TrendingUp size={20} />}
          accentColor={machine.status === 'Critical' ? 'rose' : 'mint'}
          delta={machine.status}
          deltaType={machine.status === 'Healthy' ? 'positive' : 'negative'}
        />
      </div>

      {/* Charts */}
      <div className="grid gap-6 lg:grid-cols-2">
        <div className="rounded-xl border border-border bg-card p-4 shadow-sm">
          <h3 className="mb-4 text-sm font-semibold text-foreground">Confidence Over Time</h3>
          {chartData.length > 0 ? (
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={chartData}>
                  <XAxis dataKey="date" stroke="var(--muted-foreground)" fontSize={12} />
                  <YAxis stroke="var(--muted-foreground)" fontSize={12} domain={[0, 100]} />
                  <Tooltip
                    contentStyle={{
                      background: 'var(--bg-card)',
                      border: '1px solid var(--border)',
                      borderRadius: '8px',
                    }}
                    labelStyle={{ color: 'var(--foreground)' }}
                  />
                  <Legend />
                  <Line type="monotone" dataKey="confidence" stroke="#A8C8EC" strokeWidth={2} name="Confidence %" />
                </LineChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <EmptyState title="No data" description="No diagnosis history to chart yet." />
          )}
        </div>

        <div className="rounded-xl border border-border bg-card p-4 shadow-sm">
          <h3 className="mb-4 text-sm font-semibold text-foreground">Recent Severity</h3>
          <div className="space-y-3">
            {diagnosisHistory?.length ? (
              diagnosisHistory.slice(0, 8).map((d) => (
                <div
                  key={String((d as Record<string, unknown>).id)}
                  className="flex items-center justify-between rounded-lg border border-border p-3"
                >
                  <div className="min-w-0 flex-1">
                    <p className="truncate text-sm font-medium text-foreground">
                      {((d as Record<string, unknown>).diagnosis as string) || 'Diagnosis'}
                    </p>
                    <p className="text-xs text-muted-foreground">
                      {new Date((d as Record<string, unknown>).created_at as string).toLocaleDateString()}
                    </p>
                  </div>
                  <StatusBadge status={(d as Record<string, unknown>).severity as string} size="sm" />
                </div>
              ))
            ) : (
              <EmptyState title="No data" description="No diagnosis history to chart yet." />
            )}
          </div>
        </div>
      </div>

      {/* Diagnosis History */}
      <div className="rounded-xl border border-border bg-card shadow-sm">
        <div className="flex items-center justify-between p-5 pb-0">
          <h3 className="text-sm font-semibold text-foreground">Diagnosis History</h3>
          {diagError && (
            <button
              onClick={() => refetchDiag()}
              className="text-xs font-medium text-primary hover:underline"
            >
              Retry
            </button>
          )}
        </div>
        <div className="overflow-x-auto p-5">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-border text-xs text-muted-foreground">
                <th className="pb-2 font-medium">Date</th>
                <th className="pb-2 font-medium">Diagnosis</th>
                <th className="pb-2 font-medium">Severity</th>
                <th className="pb-2 font-medium">Confidence</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {diagnosisHistory?.length ? (
                diagnosisHistory.map((d: Record<string, unknown>) => (
                  <tr key={String(d.id)} className="hover:bg-secondary/30">
                    <td className="py-2.5 text-sm text-muted-foreground">
                      {new Date(d.created_at as string).toLocaleString()}
                    </td>
                    <td className="py-2.5 text-sm font-medium text-foreground">
                      {(d.diagnosis as string)?.slice(0, 100)}
                    </td>
                    <td className="py-2.5"><StatusBadge status={d.severity as string} size="sm" /></td>
                    <td className="py-2.5 text-sm text-muted-foreground">
                      {Math.round((d.confidence as number) * 100)}%
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan={4}>
                    <EmptyState title="No diagnoses" description="No diagnosis history for this machine yet." />
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Maintenance History */}
      <div className="rounded-xl border border-border bg-card shadow-sm">
        <div className="flex items-center justify-between p-5 pb-0">
          <h3 className="text-sm font-semibold text-foreground">Maintenance History</h3>
          {maintError && (
            <button
              onClick={() => refetchMaint()}
              className="text-xs font-medium text-primary hover:underline"
            >
              Retry
            </button>
          )}
        </div>
        <div className="overflow-x-auto p-5">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-border text-xs text-muted-foreground">
                <th className="pb-2 font-medium">Date</th>
                <th className="pb-2 font-medium">Type</th>
                <th className="pb-2 font-medium">Status</th>
                <th className="pb-2 font-medium">Technician</th>
                <th className="pb-2 font-medium">Description</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
               {maintenanceHistory?.length ? (
                maintenanceHistory.map((m) => {
                  const record = m as Record<string, unknown>;
                  return (
                    <tr key={String(record.id)} className="hover:bg-secondary/30">
                      <td className="py-2.5 text-sm text-muted-foreground">
                        {new Date(record.created_at as string).toLocaleDateString()}
                      </td>
                      <td className="py-2.5 text-sm font-medium text-foreground">
                        {(record.maintenance_type as string) || '—'}
                      </td>
                      <td className="py-2.5"><StatusBadge status={record.status as string} size="sm" /></td>
                      <td className="py-2.5 text-sm text-muted-foreground">
                        {(record.assigned_technician as string) || '—'}
                      </td>
                      <td className="py-2.5 text-sm text-muted-foreground">
                        {((record.description as string) || '—').slice(0, 100)}
                      </td>
                    </tr>
                  );
                })
              ) : (
                <tr>
                  <td colSpan={5}>
                    <EmptyState title="No records" description="No maintenance history for this machine yet." />
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
