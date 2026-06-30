import { useParams, Link } from 'react-router-dom';
import { ArrowLeft, FileText, Download, Printer, Share2 } from 'lucide-react';
import { useReports, useReport } from '../hooks/queries';
import { LoadingSkeleton } from '../components/LoadingSkeleton';
import { ErrorState } from '../components/ErrorState';
import { EmptyState } from '../components/EmptyState';
import { Button } from '../components/ui/button';
import { Card } from '../components/ui/card';

export default function ReportViewer() {
  const { id } = useParams<{ id: string }>();
  const { data: reports = [], isLoading, error, refetch } = useReports();

  const { data: report } = useReport(id);

  if (isLoading) return <LoadingSkeleton type="card" count={4} />;
  if (error) return <ErrorState title="Failed to load report" description="Could not fetch report details." onRetry={() => refetch()} />;
  if (!report) {
    return (
      <div className="mx-auto max-w-3xl space-y-6">
        <div className="flex items-center gap-3">
          <Link to="/reports" className="rounded-lg p-2 text-muted-foreground hover:bg-secondary hover:text-foreground">
            <ArrowLeft size={20} />
          </Link>
          <div>
            <h1 className="text-2xl font-bold text-foreground">Report Not Found</h1>
            <p className="text-sm text-muted-foreground">The requested report could not be located.</p>
          </div>
        </div>
        <EmptyState
          title="Report missing"
          description="It may have been deleted or the ID is incorrect."
          icon={<FileText size={32} />}
          action={<Button onClick={() => refetch()}>Retry</Button>}
        />
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex items-center gap-3">
          <Link to="/reports" className="rounded-lg p-2 text-muted-foreground hover:bg-secondary hover:text-foreground">
            <ArrowLeft size={20} />
          </Link>
          <div>
            <h1 className="text-2xl font-bold text-foreground">{report.name}</h1>
            <p className="text-sm text-muted-foreground">
              {report.machineName} · {report.type} · {report.date}
            </p>
          </div>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" size="sm">
            <Printer size={14} /> Print
          </Button>
          <Button variant="outline" size="sm">
            <Share2 size={14} /> Share
          </Button>
          <Button size="sm">
            <Download size={14} /> Download PDF
          </Button>
        </div>
      </div>

      <Card className="p-6">
        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <div className="text-xs text-muted-foreground">Machine</div>
            <div className="mt-1 text-sm font-medium text-foreground">{report.machineName}</div>
          </div>
          <div>
            <div className="text-xs text-muted-foreground">Type</div>
            <div className="mt-1 text-sm font-medium text-foreground">{report.type}</div>
          </div>
          <div>
            <div className="text-xs text-muted-foreground">Author</div>
            <div className="mt-1 text-sm font-medium text-foreground">{report.author}</div>
          </div>
          <div>
            <div className="text-xs text-muted-foreground">Status</div>
            <div className="mt-1 text-sm font-medium text-foreground">{report.status}</div>
          </div>
        </div>
      </Card>

      <Card className="p-6">
        <h3 className="text-sm font-semibold text-foreground">Report Contents</h3>
        <p className="mt-2 text-sm text-muted-foreground">
          This is a report viewer placeholder. The full PDF report is generated server-side and can be downloaded using the button above.
        </p>
        <div className="mt-4 rounded-lg border border-dashed border-border p-8 text-center text-sm text-muted-foreground">
          <FileText size={32} className="mx-auto mb-2 opacity-40" />
          PDF preview not available in this build.
        </div>
      </Card>
    </div>
  );
}
