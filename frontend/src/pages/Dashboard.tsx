import { useMemo } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  Activity,
  AlertTriangle,
  Server,
  TrendingUp,
  ArrowUpRight,
  Upload,
  Zap,
  ChevronRight,
  Clock,
} from 'lucide-react';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  Legend,
} from 'recharts';
import { useMachines, useAlerts, useActivities, useReports, useDashboardTrends } from '../hooks/queries';
import { StatusBadge } from '../components/StatusBadge';
import { StatCard } from '../components/StatCard';
import { LoadingSkeleton } from '../components/LoadingSkeleton';
import { EmptyState } from '../components/EmptyState';
import { MachineCard } from '../components/MachineCard';
import { Button } from '../components/ui/button';
import type { Alert, Activity as ActivityType, Report, Machine } from '../types';

const CHART_COLORS = ['#A7F3D0', '#FDE68A', '#FCA5A5'];

function timeAgo(iso: string) {
  const diff = Date.now() - new Date(iso).getTime();
  const m = Math.floor(diff / 60000);
  if (m < 1) return 'Just now';
  if (m < 60) return `${m}m ago`;
  const h = Math.floor(m / 60);
  if (h < 24) return `${h}h ago`;
  return `${Math.floor(h / 24)}d ago`;
}

export default function Dashboard() {
  const navigate = useNavigate();
  const { data: machines = [], isLoading: machinesLoading } = useMachines();
  const { data: alerts = [], isLoading: alertsLoading } = useAlerts();
  const { data: activities = [], isLoading: activitiesLoading } = useActivities();
  const { data: reports = [], isLoading: reportsLoading } = useReports();
  const { data: trends } = useDashboardTrends();

  const isLoading = machinesLoading || alertsLoading || activitiesLoading || reportsLoading;
  const activeAlerts = alerts.filter((x: Alert) => !x.dismissed);

  const criticalMachines = machines.filter((m) => m.status === 'Critical');

  const healthyCount = machines.filter((m) => m.status === 'Healthy').length;
  const warningCount = machines.filter((m) => m.status === 'Warning').length;
  const criticalCount = machines.filter((m) => m.status === 'Critical').length;
  const avgHealth = machines.length ? Math.round(machines.reduce((s, m) => s + m.healthScore, 0) / machines.length) : 0;

  const fleetDistribution = [
    { name: 'Healthy', value: healthyCount },
    { name: 'Warning', value: warningCount },
    { name: 'Critical', value: criticalCount },
  ];

  if (isLoading) return <LoadingSkeleton type="card" count={4} />;

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-foreground">Command Center</h1>
          <p className="text-sm text-muted-foreground">
            Real-time industrial asset intelligence — {machines.length} machines monitored
          </p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" size="sm" onClick={() => navigate('/upload')}>
            <Upload size={14} /> Upload Data
          </Button>
          <Button size="sm" onClick={() => navigate('/diagnosis')}>
            <Zap size={14} /> Run Diagnosis
          </Button>
        </div>
      </div>

      {criticalMachines.length > 0 && (
        <div className="flex items-center justify-between rounded-xl border border-critical/30 bg-critical/5 px-4 py-3">
          <div className="flex items-center gap-3">
            <AlertTriangle size={20} className="text-critical" />
            <span className="text-sm font-medium text-foreground">
              <strong>{criticalMachines.length} machine{criticalMachines.length > 1 ? 's' : ''}</strong> require immediate attention:{' '}
              {criticalMachines.map((m) => m.name).join(', ')}
            </span>
          </div>
          <Link to="/machines" className="text-sm font-medium text-primary hover:underline">
            View Fleet <ChevronRight size={14} />
          </Link>
        </div>
      )}

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0 }}>
          <StatCard label="Total Fleet" value={machines.length} icon={<Server size={20} />} accentColor="blue" />
        </motion.div>
        <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.05 }}>
          <StatCard
            label="Active Alerts"
            value={activeAlerts.length}
            icon={<AlertTriangle size={20} />}
            accentColor="rose"
            delta={criticalCount > 0 ? `${criticalCount} Critical` : null}
            deltaType="negative"
          />
        </motion.div>
        <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }}>
          <StatCard
            label="Fleet Health Score"
            value={`${avgHealth}%`}
            icon={<Activity size={20} />}
            accentColor="mint"
            delta={`${healthyCount} healthy`}
            deltaType="positive"
          />
        </motion.div>
        <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.15 }}>
          <StatCard
            label="Fleet Uptime"
            value="98.4%"
            icon={<TrendingUp size={20} />}
            accentColor="lavender"
            delta="+0.3% vs last month"
            deltaType="positive"
          />
        </motion.div>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="rounded-xl border border-border bg-card p-4 shadow-sm lg:col-span-2">
          <h3 className="mb-4 text-sm font-semibold text-foreground">Health Trends</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={trends?.healthTrend || []}>
                <XAxis dataKey="month" stroke="var(--muted-foreground)" fontSize={12} />
                <YAxis stroke="var(--muted-foreground)" fontSize={12} domain={[0, 100]} />
                <Tooltip
                  contentStyle={{ background: 'var(--bg-card)', border: '1px solid var(--border)', borderRadius: '8px' }}
                  labelStyle={{ color: 'var(--foreground)' }}
                />
                <Legend />
                <Line type="monotone" dataKey="cv01" stroke="#A8C8EC" strokeWidth={2} name="CV-001" />
                <Line type="monotone" dataKey="cnc04" stroke="#F5D9A8" strokeWidth={2} name="CNC-004" />
                <Line type="monotone" dataKey="bl02" stroke="#A8E6C1" strokeWidth={2} name="BL-002" />
                <Line type="monotone" dataKey="ac08" stroke="#F2B8C2" strokeWidth={2} name="AC-008" />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
        <div className="rounded-xl border border-border bg-card p-4 shadow-sm">
          <h3 className="mb-4 text-sm font-semibold text-foreground">Fleet Distribution</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={fleetDistribution} cx="50%" cy="50%" innerRadius={50} outerRadius={80} paddingAngle={5} dataKey="value">
                  {fleetDistribution.map((entry, index) => (
                    <Cell key={index} fill={CHART_COLORS[index % CHART_COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{ background: 'var(--bg-card)', border: '1px solid var(--border)', borderRadius: '8px' }}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>
          <div className="mt-4 flex flex-col gap-2">
            {fleetDistribution.map((item, i) => (
              <div key={item.name} className="flex items-center justify-between text-xs">
                <div className="flex items-center gap-2">
                  <span className="h-2.5 w-2.5 rounded-full" style={{ background: CHART_COLORS[i] }} />
                  <span className="text-muted-foreground">{item.name}</span>
                </div>
                <span className="font-semibold text-foreground">{item.value}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="space-y-6 lg:col-span-2">
          <div className="rounded-xl border border-border bg-card p-5 shadow-sm">
            <div className="flex items-center justify-between">
              <h3 className="text-sm font-semibold text-foreground">Fleet Status Overview</h3>
              <Link to="/machines" className="text-xs font-medium text-primary hover:underline">
                View all <ArrowUpRight size={12} />
              </Link>
            </div>
            <div className="mt-4 space-y-4">
              {machines.slice(0, 6).map((m) => (
                <MachineCard key={m.id} machine={m} />
              ))}
            </div>
          </div>
        </div>

        <div className="space-y-6">
          <div className="rounded-xl border border-border bg-card p-5 shadow-sm">
            <div className="flex items-center justify-between">
              <h3 className="text-sm font-semibold text-foreground">Active Alerts</h3>
              <span className="rounded-full bg-secondary px-2 py-0.5 text-xs font-semibold text-muted-foreground">
                {activeAlerts.length}
              </span>
            </div>
            <div className="mt-4 space-y-3">
              {activeAlerts.length === 0 ? (
                <p className="text-sm text-muted-foreground">No active alerts. Fleet is healthy.</p>
              ) : (
                activeAlerts.map((a) => (
                  <div key={a.id} className="rounded-lg border border-border p-3">
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-xs font-medium text-foreground">{a.machineName}</span>
                      <StatusBadge status={a.severity} size="sm" />
                    </div>
                    <p className="mt-1.5 text-xs text-muted-foreground line-clamp-2">{a.message}</p>
                    <div className="mt-1.5 flex items-center gap-1 text-[10px] text-muted-foreground">
                      <Clock size={10} /> {timeAgo(a.timestamp)}
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>

          <div className="rounded-xl border border-border bg-card p-5 shadow-sm">
            <h3 className="text-sm font-semibold text-foreground">Recent Activity</h3>
            <div className="mt-4 space-y-4">
              {activities.map((a) => (
                <div key={a.id} className="flex gap-3">
                  <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-secondary text-xs">
                    {a.icon === 'diagnosis' ? '⚡' :
                     a.icon === 'upload' ? '📤' :
                     a.icon === 'report' ? '📄' :
                     a.icon === 'maintenance' ? '🔧' :
                     a.icon === 'registration' ? '➕' : '•'}
                  </div>
                  <div className="min-w-0">
                    <p className="text-sm font-medium text-foreground">{a.title}</p>
                    <p className="text-xs text-muted-foreground line-clamp-2">{a.description}</p>
                    <p className="mt-0.5 text-[10px] text-muted-foreground">
                      {a.user} · {timeAgo(a.timestamp)}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      <div className="rounded-xl border border-border bg-card shadow-sm">
        <div className="flex items-center justify-between p-5 pb-0">
          <h3 className="text-sm font-semibold text-foreground">Recent Reports</h3>
          <Link to="/reports" className="text-xs font-medium text-primary hover:underline">
            View all <ArrowUpRight size={12} />
          </Link>
        </div>
        <div className="overflow-x-auto p-5">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-border text-xs text-muted-foreground">
                <th className="pb-2 font-medium">Report</th>
                <th className="pb-2 font-medium">Machine</th>
                <th className="pb-2 font-medium">Date</th>
                <th className="pb-2 font-medium">Type</th>
                <th className="pb-2 font-medium">Author</th>
                <th className="pb-2 font-medium">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {reports.slice(0, 5).map((r) => (
                <tr key={r.id} className="hover:bg-secondary/30">
                  <td className="py-2.5 text-sm font-medium text-foreground">
                    <Link to={`/reports/${r.id}`} className="hover:underline">{r.name}</Link>
                  </td>
                  <td className="py-2.5 text-sm text-muted-foreground">{r.machineName}</td>
                  <td className="py-2.5 text-sm text-muted-foreground">{r.date}</td>
                  <td className="py-2.5"><StatusBadge status={r.type} size="sm" /></td>
                  <td className="py-2.5 text-sm text-muted-foreground">{r.author}</td>
                  <td className="py-2.5"><StatusBadge status={r.status} size="sm" /></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
