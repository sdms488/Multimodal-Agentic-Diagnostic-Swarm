import { Link, useNavigate } from 'react-router-dom';
import { useState } from 'react';
import { FileText, ArrowUpRight } from 'lucide-react';
import { useReports } from '../hooks/queries';
import { LoadingSkeleton } from '../components/LoadingSkeleton';
import { EmptyState } from '../components/EmptyState';
import { StatusBadge } from '../components/StatusBadge';
import { Button } from '../components/ui/button';
import { Card } from '../components/ui/card';

export default function Reports() {
  const navigate = useNavigate();
  const { data: reports = [], isLoading } = useReports();

  if (isLoading) return <LoadingSkeleton type="card" count={6} />;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-foreground">Reports & Analytics</h1>
        <p className="text-sm text-muted-foreground">Generated diagnostic and maintenance reports</p>
      </div>

      {reports.length === 0 ? (
        <Card className="p-8">
          <EmptyState title="No reports found" description="Reports will appear here after diagnosis runs." icon={<FileText size={32} />} />
        </Card>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {reports.map((r) => (
            <Card key={r.id} hover className="p-5">
              <div className="flex items-start justify-between">
                <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-secondary">
                  <FileText size={20} className="text-primary" />
                </div>
                <StatusBadge status={r.status} size="sm" />
              </div>
              <h3 className="mt-3 text-sm font-semibold text-foreground">
                <Link to={`/reports/${r.id}`} className="hover:underline">{r.name}</Link>
              </h3>
              <p className="mt-1 text-xs text-muted-foreground">{r.machineName} · {r.type}</p>
              <div className="mt-3 flex items-center justify-between">
                <span className="text-xs text-muted-foreground">{r.date} · {r.author}</span>
              <Button variant="ghost" size="icon" className="h-8 w-8" onClick={() => navigate(`/reports/${r.id}`)}>
                <ArrowUpRight size={14} />
              </Button>
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
