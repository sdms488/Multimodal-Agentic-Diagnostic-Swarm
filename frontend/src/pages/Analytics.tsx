import { useQuery } from '@tanstack/react-query';
import { useMachines, useAlerts, useActivities } from '../hooks/queries';
import { StatCard } from '../components/StatCard';
import { LoadingSkeleton } from '../components/LoadingSkeleton';
import { ErrorState } from '../components/ErrorState';
import { EmptyState } from '../components/EmptyState';
import {
  BarChart,
  Bar,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  Legend,
  PieChart,
  Pie,
  Cell,
} from 'recharts';
import { Activity, AlertTriangle, Server, TrendingUp } from 'lucide-react';

const CHART_COLORS = ['#A7F3D0', '#FDE68A', '#FCA5A5', '#A8C8EC'];

export default function Analytics() {
  const { data: machines, isLoading: machinesLoading, error: machinesError, refetch: refetchMachines } = useMachines();
  const { data: alerts, isLoading: alertsLoading, error: alertsError, refetch: refetchAlerts } = useAlerts();
  const { data: activities, isLoading: activitiesLoading, error: activitiesError, refetch: refetchActivities } = useActivities();

  if (machinesLoading || alertsLoading || activitiesLoading) {
    return <LoadingSkeleton type="card" count={4} />;
  }

  const error = machinesError || alertsError || activitiesError;
  if (error) {
    return (
      <ErrorState
        title="Failed to load analytics"
        description={error.message}
        onRetry={() => {
          refetchMachines();
          refetchAlerts();
          refetchActivities();
        }}
      />
    );
  }

  const machineList = machines ?? [];
  const alertList = alerts ?? [];

  const statusCounts = machineList.reduce(
    (acc: Record<string, number>, m) => {
      acc[m.status] = (acc[m.status] || 0) + 1;
      return acc;
    },
    {} as Record<string, number>
  );
  const distribution = Object.entries(statusCounts).map(([name, value]) => ({
    name,
    value,
  }));

  const healthByMachine = machineList.map((m) => ({
    name: m.name,
    health: m.healthScore,
    failure: m.failureProbability,
  }));

  const alertBySeverity = alertList.reduce(
    (acc: Record<string, number>, a) => {
      acc[a.severity] = (acc[a.severity] || 0) + 1;
      return acc;
    },
    {} as Record<string, number>
  );
  const severityChart = Object.entries(alertBySeverity).map(([name, value]) => ({
    name,
    value,
  }));

  const avgHealth =
    machineList.length > 0
      ? Math.round(machineList.reduce((s, m) => s + m.healthScore, 0) / machineList.length)
      : 0;

  const avgRul = machineList.length > 0
    ? Math.round(machineList.reduce((s, m) => s + (m.rul || 0), 0) / machineList.length)
    : 0;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-foreground">Analytics</h1>
        <p className="text-sm text-muted-foreground">
          Fleet performance, health trends, and operational insights
        </p>
      </div>

      {/* Stat Cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard label="Total Fleet" value={machineList.length} icon={<Server size={20} />} accentColor="blue" />
        <StatCard label="Avg Health" value={`${avgHealth}%`} icon={<Activity size={20} />} accentColor="mint" />
        <StatCard label="Avg RUL" value={`${avgRul} days`} icon={<TrendingUp size={20} />} accentColor="lavender" />
        <StatCard label="Active Alerts" value={alertList.length} icon={<AlertTriangle size={20} />} accentColor="rose" deltaType={alertList.length > 0 ? 'negative' : 'positive'} />
      </div>

      {/* Charts */}
      <div className="grid gap-6 lg:grid-cols-2">
        <div className="rounded-xl border border-border bg-card p-4 shadow-sm">
          <h3 className="mb-4 text-sm font-semibold text-foreground">Health vs Failure Probability</h3>
          {healthByMachine.length > 0 ? (
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={healthByMachine}>
                  <XAxis dataKey="name" stroke="var(--muted-foreground)" fontSize={11} />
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
                  <Bar dataKey="health" fill="#A8C8EC" radius={[4, 4, 0, 0]} name="Health %" />
                  <Bar dataKey="failure" fill="#F2B8C2" radius={[4, 4, 0, 0]} name="Failure %" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <ErrorState title="No data" description="No machine data available." />
          )}
        </div>

        <div className="rounded-xl border border-border bg-card p-4 shadow-sm">
          <h3 className="mb-4 text-sm font-semibold text-foreground">Fleet Status Distribution</h3>
          {distribution.length > 0 ? (
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={distribution}
                    cx="50%"
                    cy="50%"
                    innerRadius={50}
                    outerRadius={80}
                    paddingAngle={5}
                    dataKey="value"
                  >
                    {distribution.map((entry, index) => (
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
                  <Legend />
                </PieChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <EmptyState title="No data" description="No distribution data available." />
          )}
        </div>
      </div>

      {/* Alert Severity */}
      <div className="rounded-xl border border-border bg-card p-4 shadow-sm">
        <h3 className="mb-4 text-sm font-semibold text-foreground">Alerts by Severity</h3>
        {severityChart.length > 0 ? (
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={severityChart}>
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
                <Line type="monotone" dataKey="value" stroke="#A8C8EC" strokeWidth={2} name="Alert Count" />
              </LineChart>
            </ResponsiveContainer>
          </div>
        ) : (
          <EmptyState title="No alerts" description="No active alerts to chart." />
        )}
      </div>
    </div>
  );
}
