import { CheckCircle, Circle, Loader2 } from 'lucide-react';

type AgentStatus = 'idle' | 'running' | 'done';

const AGENT_META: Record<string, { name: string; icon: string; color: string }> = {
  vision: { name: 'Vision Agent', icon: '👁', color: '#A8C8EC' },
  video: { name: 'Video Agent', icon: '🎥', color: '#C9C5F0' },
  retrieval: { name: 'Retrieval Agent', icon: '📄', color: '#A8E6C1' },
  mechanical: { name: 'Mechanical Agent', icon: '⚙️', color: '#F5D9A8' },
  electrical: { name: 'Electrical Agent', icon: '⚡', color: '#F5D9A8' },
  safety: { name: 'Safety Agent', icon: '🛡️', color: '#F2B8C2' },
  maintenance: { name: 'Maintenance Agent', icon: '🔧', color: '#C4B5FD' },
  consensus: { name: 'Consensus Agent', icon: '📊', color: '#93C5FD' },
  report: { name: 'Report Agent', icon: '📝', color: '#A7F3D0' },
};

export function DiagnosisProgress({
  agentStates,
  logs,
  logsEndRef,
  runState,
  resultSummary,
  onReset,
  onDownload,
  generatingReport,
}: {
  agentStates: Record<string, AgentStatus>;
  logs: { id: number; msg: string; ts: string }[];
  logsEndRef: React.RefObject<HTMLDivElement>;
  runState: 'idle' | 'running' | 'done';
  resultSummary: { confidence?: number } | null;
  onReset: () => void;
  onDownload: () => void;
  generatingReport: boolean;
}) {
  const agentList = Object.keys(AGENT_META);

  return (
    <div className="grid gap-6 lg:grid-cols-3">
      <div className="lg:col-span-2 space-y-4">
        <div className="rounded-xl border border-border bg-card p-4 shadow-sm">
          <h3 className="mb-3 text-sm font-semibold text-foreground">Agent Pipeline</h3>
          <div className="space-y-2">
            {agentList.map((id, i) => {
              const meta = AGENT_META[id];
              const state = agentStates[id] || 'idle';
              return (
                <div
                  key={id}
                  className={`flex items-center gap-3 rounded-lg border p-3 transition-colors ${
                    state === 'done'
                      ? 'border-green-200 bg-green-50/50 dark:border-green-800 dark:bg-green-950/30'
                      : state === 'running'
                      ? 'border-blue-200 bg-blue-50/50 dark:border-blue-800 dark:bg-blue-950/30'
                      : 'border-border bg-secondary/30'
                  }`}
                >
                  <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg text-lg" style={{ background: `${meta.color}22` }}>
                    {meta.icon}
                  </div>
                  <div className="min-w-0 flex-1">
                    <div className="text-sm font-medium text-foreground">{meta.name}</div>
                    <div className="text-xs text-muted-foreground">
                      {state === 'idle' && '⏸ Standby'}
                      {state === 'running' && '⚡ Analyzing...'}
                      {state === 'done' && '✓ Complete'}
                    </div>
                  </div>
                  <div className="shrink-0">
                    {state === 'idle' && <Circle size={18} className="text-muted-foreground/40" />}
                    {state === 'running' && <Loader2 size={18} style={{ color: meta.color }} className="animate-spin" />}
                    {state === 'done' && <CheckCircle size={18} style={{ color: 'var(--status-healthy-text)' }} />}
                  </div>
                </div>
              );
            })}
          </div>

          {runState === 'done' && (
            <div className="mt-4 rounded-xl border border-green-200 bg-green-50 p-4 dark:border-green-800 dark:bg-green-950/30">
              <div className="flex items-center gap-2 text-green-700 dark:text-green-300">
                <CheckCircle size={20} />
                <span className="font-semibold">Diagnosis Complete</span>
              </div>
              <p className="mt-1 text-xs text-green-600 dark:text-green-400">
                {resultSummary?.confidence ? `${Math.round(resultSummary.confidence * 100)}% confidence` : 'Report ready'}
              </p>
              <div className="mt-3 flex gap-2">
                <button
                  onClick={onDownload}
                  disabled={generatingReport}
                  className="rounded-lg bg-green-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-green-700 disabled:opacity-50"
                >
                  {generatingReport ? 'Generating Report...' : 'Download Report'}
                </button>
                <button
                  onClick={onReset}
                  className="rounded-lg border border-border px-3 py-1.5 text-xs font-semibold text-foreground hover:bg-secondary"
                >
                  New Diagnosis
                </button>
              </div>
            </div>
          )}
        </div>
      </div>

      <div className="rounded-xl border border-border bg-card shadow-sm">
        <div className="flex items-center gap-2 border-b border-border p-3">
          <div className="flex gap-1.5">
            <span className="h-2.5 w-2.5 rounded-full bg-red-400" />
            <span className="h-2.5 w-2.5 rounded-full bg-amber-400" />
            <span className="h-2.5 w-2.5 rounded-full bg-green-400" />
          </div>
          <span className="text-xs font-medium text-muted-foreground">diagnostic-swarm — live output</span>
        </div>
        <div
          ref={logsEndRef}
          className="h-96 overflow-y-auto bg-secondary/30 p-3 font-mono text-xs"
        >
          {logs.map((l) => (
            <div key={l.id} className="flex gap-2 border-b border-border/50 py-1 last:border-0">
              <span className="shrink-0 text-muted-foreground">{l.ts}</span>
              <span className="text-foreground">{l.msg}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
