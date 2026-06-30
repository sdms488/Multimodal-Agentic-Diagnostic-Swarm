type Status = 'Healthy' | 'Warning' | 'Critical' | 'Running' | 'Completed' | 'Failed' | 'Pending';

const statusStyles: Record<Status, string> = {
  Healthy: 'bg-healthy text-healthy-foreground',
  Warning: 'bg-warning text-warning-foreground',
  Critical: 'bg-critical text-critical-foreground',
  Running: 'bg-running text-running-foreground',
  Completed: 'bg-completed text-completed-foreground',
  Failed: 'bg-failed text-failed-foreground',
  Pending: 'bg-pending text-pending-foreground',
};

export function StatusBadge({ status, size = 'md' }: { status: Status | string; size?: 'sm' | 'md' }) {
  const normalized = status as Status;
  const className = statusStyles[normalized] || 'bg-secondary text-secondary-foreground';
  return (
    <span className={`inline-flex items-center rounded-full font-semibold ${size === 'sm' ? 'px-2 py-0.5 text-[11px]' : 'px-3 py-1 text-xs'} ${className}`}>
      {status}
    </span>
  );
}
