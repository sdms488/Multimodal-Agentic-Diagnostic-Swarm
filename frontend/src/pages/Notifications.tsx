import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { useAlerts } from '../hooks/queries';
import { StatusBadge } from '../components/StatusBadge';
import { LoadingSkeleton } from '../components/LoadingSkeleton';
import { ErrorState } from '../components/ErrorState';
import { EmptyState } from '../components/EmptyState';
import { Bell, CheckCheck, RefreshCw } from 'lucide-react';
import { Button } from '../components/ui/button';
import { Card } from '../components/ui/card';
import type { Alert } from '../types';

export default function Notifications() {
  const { data: alerts = [], isLoading, error, refetch } = useAlerts();
  const [filter, setFilter] = useState<'all' | 'Critical' | 'Warning' | 'Healthy'>('all');

  const filtered = filter === 'all'
    ? alerts
    : alerts.filter((a) => a.severity === filter);

  const counts = {
    all: alerts.length,
    Critical: alerts.filter((a) => a.severity === 'Critical').length,
    Warning: alerts.filter((a) => a.severity === 'Warning').length,
    Healthy: alerts.filter((a) => a.severity === 'Healthy').length,
  };

  if (isLoading) return <LoadingSkeleton type="list" count={6} />;
  if (error) return <ErrorState title="Failed to load notifications" description="Could not reach the backend." onRetry={() => refetch()} />;

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-foreground">Notifications</h1>
          <p className="text-sm text-muted-foreground">System alerts and machine status changes</p>
        </div>
        <Button variant="outline" size="sm" onClick={() => refetch()}>
          <RefreshCw size={14} /> Refresh
        </Button>
      </div>

      <div className="flex flex-wrap gap-2">
        {(['all', 'Critical', 'Warning', 'Healthy'] as const).map((f) => (
          <button
            key={f}
            onClick={() => setFilter(f)}
            className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition-colors ${
              filter === f
                ? 'bg-primary text-primary-foreground'
                : 'bg-secondary text-muted-foreground hover:bg-secondary/80'
            }`}
          >
            {f === 'all' ? 'All' : f} <span className="ml-1 opacity-70">({counts[f]})</span>
          </button>
        ))}
      </div>

      {filtered.length === 0 ? (
        <Card className="p-8">
          <EmptyState
            title="No notifications"
            description="You're all caught up. No alerts match your filter."
            icon={<Bell size={32} />}
          />
        </Card>
      ) : (
        <div className="space-y-3">
          {filtered.map((alert) => (
            <NotificationRow key={alert.id} alert={alert} onDismiss={() => {}} />
          ))}
        </div>
      )}

      {filtered.length > 0 && (
        <div className="flex justify-end">
          <Button variant="ghost" size="sm" className="gap-2">
            <CheckCheck size={14} /> Mark all as read
          </Button>
        </div>
      )}
    </div>
  );
}

function NotificationRow({ alert, onDismiss }: { alert: Alert; onDismiss: () => void }) {
  const timeAgo = (iso: string) => {
    const diff = Date.now() - new Date(iso).getTime();
    const m = Math.floor(diff / 60000);
    if (m < 1) return 'Just now';
    if (m < 60) return `${m}m ago`;
    const h = Math.floor(m / 60);
    if (h < 24) return `${h}h ago`;
    return `${Math.floor(h / 24)}d ago`;
  };

  return (
    <Card className="p-4">
      <div className="flex items-start justify-between gap-3">
        <div className="flex-1">
          <div className="flex items-center gap-2">
            <span className="text-sm font-medium text-foreground">{alert.machineName}</span>
            <StatusBadge status={alert.severity} size="sm" />
          </div>
          <p className="mt-1 text-sm text-muted-foreground">{alert.message}</p>
          <p className="mt-1.5 text-xs text-muted-foreground">{timeAgo(alert.timestamp)}</p>
        </div>
        <Button variant="ghost" size="icon" className="h-8 w-8 shrink-0" onClick={onDismiss}>
          <Bell size={14} />
        </Button>
      </div>
    </Card>
  );
}
