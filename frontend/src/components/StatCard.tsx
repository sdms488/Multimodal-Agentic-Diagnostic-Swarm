import { ReactNode } from 'react';

export function StatCard({
  label,
  value,
  icon,
  delta,
  deltaType,
  accentColor = 'blue',
}: {
  label: string;
  value: string | number;
  icon?: React.ReactNode;
  delta?: string | null;
  deltaType?: 'positive' | 'negative' | 'neutral';
  accentColor?: string;
}) {
  const accentClasses: Record<string, string> = {
    blue: 'border-l-blue-400',
    mint: 'border-l-mint',
    rose: 'border-l-rose-400',
    amber: 'border-l-amber-400',
    lavender: 'border-l-lavender',
  };
  return (
    <div className={`rounded-xl border border-border bg-card p-4 shadow-sm border-l-4 ${accentClasses[accentColor] || accentClasses.blue}`}>
      <div className="flex items-center justify-between">
        <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-secondary text-foreground">
          {icon}
        </div>
        {delta && (
          <span
            className={`text-xs font-medium ${
              deltaType === 'negative' ? 'text-destructive' : deltaType === 'positive' ? 'text-green-600 dark:text-green-400' : 'text-muted-foreground'
            }`}
          >
            {delta}
          </span>
        )}
      </div>
      <div className="mt-2 text-2xl font-bold text-foreground">{typeof value === 'number' ? value.toLocaleString() : value}</div>
      <div className="text-xs text-muted-foreground">{label}</div>
    </div>
  );
}
