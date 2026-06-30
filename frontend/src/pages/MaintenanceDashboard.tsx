import { useQuery } from '@tanstack/react-query';
import { useMaintenanceHistory, useMachines } from '../hooks/queries';
import { StatCard } from '../components/StatCard';
import { StatusBadge } from '../components/StatusBadge';
import { LoadingSkeleton } from '../components/LoadingSkeleton';
import { ErrorState } from '../components/ErrorState';
import { EmptyState } from '../components/EmptyState';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  Legend,
  PieChart,
  Pie,
  Cell,
} from 'recharts';
import { Wrench, Calendar, CheckCircle, AlertTriangle } from 'lucide-react';

const CHART_COLORS = ['#A7F3D0', '#FDE68A', '#FCA5A5', '#A8C8EC'];

export default function MaintenanceDashboard() {
  const { data: machines, isLoading: machinesLoading } = useMachines();
  const {
    data: maintenanceRecords,
    isLoading: recordsLoading,
    error,
    refetch,
  } = useMaintenanceHistory(undefined);

  if (machinesLoading || recordsLoading) {
    return <LoadingSkeleton type="card" count={3} />;
  }

  if (error) {
    return <ErrorState title="Failed to load maintenance data" description={error.message} onRetry={() => refetch()} />;
  }

  const records = (maintenanceRecords ?? []) as Record<string, unknown>[];
  const total = records.length;
  const scheduled = records.filter((r) => (r.status as string) === 'Scheduled').length;
  const completed = records.filter((r) => (r.status as string) === 'completed').length;
  const overdue = records.filter((r) => {
    if ((r.status as string) !== 'Scheduled' || !r.scheduled_date) return false;
    return new Date(r.scheduled_date as string) < new Date();
  }).length;

  const byType =
    records.length > 0
      ? Object.values(
          records.reduce(
            (acc: Record<string, { name: string; value: number }>, r) => {
              const type = r.maintenance_type as string;
              acc[type] = acc[type] || { name: type, value: 0 };
              acc[type].value += 1;
              return acc;
            },
            {} as Record<string, { name: string; value: number }>
          )
        )
      : [];

  const byStatus =
    records.length > 0
      ? Object.values(
          records.reduce(
            (acc: Record<string, { name: string; value: number }>, r) => {
              const status = r.status as string;
              acc[status] = acc[status] || { name: status, value: 0 };
              acc[status].value += 1;
              return acc;
            },
            {} as Record<string, { name: string; value: number }>
          )
        )
      : [];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-foreground">Maintenance Dashboard</h1>
        <p className="text-sm text-muted-foreground">
          Fleet-wide maintenance scheduling, completion tracking, and overdue alerts
        </p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard label="Total Records" value={total} icon={<Wrench size={20} />} accentColor="blue" />
        <StatCard label="Scheduled" value={scheduled} icon={<Calendar size={20} />} accentColor="amber" />
        <StatCard label="Completed" value={completed} icon={<CheckCircle size={20} />} accentColor="mint" deltaType="positive" />
        <StatCard label="Overdue" value={overdue} icon={<AlertTriangle size={20} />} accentColor="rose" deltaType={overdue > 0 ? 'negative' : 'positive'} />
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="rounded-xl border border-border bg-card p-4 shadow-sm">
          <h3 className="mb-4 text-sm font-semibold text-foreground">Maintenance by Type</h3>
          {byType.length > 0 ? (
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={byType}>
                  <XAxis dataKey="name" stroke="var(--muted-foreground)" fontSize={12} />
                  <YAxis stroke="var(--muted-foreground)" fontSize={12} />
                  <Tooltip
                    contentStyle={{
                      background: 'var(--bg-card)',
                      border: '1px solid var(--border)',
                      borderRadius: '8px',
                    }}
                    labelStyle={{ color: 'var(--foreground)' }}
                  />
                  <Bar dataKey="value" fill="#A8C8EC" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <EmptyState title="No data" description="No maintenance records yet." />
          )}
        </div>

        <div className="rounded-xl border border-border bg-card p-4 shadow-sm">
          <h3 className="mb-4 text-sm font-semibold text-foreground">Status Distribution</h3>
          {byStatus.length > 0 ? (
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={byStatus}
                    cx="50%"
                    cy="50%"
                    innerRadius={50}
                    outerRadius={80}
                    paddingAngle={5}
                    dataKey="value"
                  >
                    {byStatus.map((entry, index) => (
                      <Cell key={index} fill={CHART_COLORS[index % CHART_COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip
                    contentStyle={{
                      background: 'var(--bg-card)',
                      border: '1px solid var(--border)',
                      borderRadius: '8px',
                    }}
                  />
                </PieChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <EmptyState title="No data" description="No status data available." />
          )}
        </div>
      </div>

      <div className="rounded-xl border border-border bg-card shadow-sm">
        <div className="p-5">
          <h3 className="text-sm font-semibold text-foreground">Recent Maintenance Records</h3>
        </div>
        <div className="overflow-x-auto">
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
              {records.length > 0 ? (
                records.slice(0, 20).map((r) => {
                  const machine = machines?.find((m) => m.id === (r.machine_id as string));
                  return (
                    <tr key={String(r.id)} className="hover:bg-secondary/30">
                      <td className="px-5 py-3 text-sm text-muted-foreground">
                        {new Date(r.created_at as string).toLocaleDateString()}
                      </td>
                      <td className="px-5 py-3 text-sm font-medium text-foreground">
                        {machine?.name || (r.machine_id as string)}
                      </td>
                      <td className="px-5 py-3 text-sm text-foreground">{(r.maintenance_type as string) || '—'}</td>
                      <td className="px-5 py-3"><StatusBadge status={(r.priority as string) || 'Medium'} size="sm" /></td>
                      <td className="px-5 py-3"><StatusBadge status={(r.status as string) || 'Scheduled'} size="sm" /></td>
                      <td className="px-5 py-3 text-sm text-muted-foreground">
                        {(r.assigned_technician as string) || '—'}
                      </td>
                      <td className="px-5 py-3 text-sm text-muted-foreground">
                        {(r.estimated_downtime as string) || '—'}
                      </td>
                    </tr>
                  );
                })
              ) : (
                <tr>
                  <td colSpan={7}>
                    <EmptyState title="No records" description="No maintenance records found." />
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
