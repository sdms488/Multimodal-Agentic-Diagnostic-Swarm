import { useState, useEffect, useRef, useMemo } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  Zap,
  Plus,
  Server,
  Building2,
} from 'lucide-react';
import {
  getCompanies,
  getMachines,
  registerMachine,
  startDiagnosis,
  createReport,
  downloadReport,
} from '../services/api';
import { useToast } from '../context/ToastContext';
import { StatusBadge } from '../components/StatusBadge';
import { DiagnosisProgress } from '../components/DiagnosisProgress';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { TextArea } from '../components/ui/input';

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

const DEFAULT_QUERY = 'Anomalous vibration and elevated temperature detected during load.';

export default function Diagnosis() {
  const [machines, setMachines] = useState<{ id: string; name: string; model?: string; status?: string; temperature?: number }[]>([]);
  const [companies, setCompanies] = useState<{ id: string; name: string }[]>([]);
  const [selectedCompany, setSelectedCompany] = useState('');
  const [selectedMachine, setSelectedMachine] = useState('');
  const [machineMode, setMachineMode] = useState<'select' | 'add'>('select');
  const [newMachine, setNewMachine] = useState({ name: '', manufacturer: '', model: '', serialNumber: '' });
  const [creatingMachine, setCreatingMachine] = useState(false);
  const [query, setQuery] = useState(DEFAULT_QUERY);
  const [runState, setRunState] = useState<'idle' | 'running' | 'done'>('idle');
  const [agentStates, setAgentStates] = useState<Record<string, 'idle' | 'running' | 'done'>>({});
  const [logs, setLogs] = useState<{ id: number; msg: string; ts: string }[]>([]);
  const [diagnosisId, setDiagnosisId] = useState<number | string | null>(null);
  const [resultSummary, setResultSummary] = useState<{ confidence?: number } | null>(null);
  const [generatedReport, setGeneratedReport] = useState<{ name?: string; id?: string; filename?: string } | null>(null);
  const [generatingReport, setGeneratingReport] = useState(false);
  const navigate = useNavigate();
  const toast = useToast();
  const logRef = useRef<HTMLDivElement>(null);
  const streamRef = useRef<EventSource | null>(null);

  useEffect(() => {
    getMachines().then((m) => setMachines(m as { id: string; name: string; model?: string; status?: string; temperature?: number }[])).catch(() => setMachines([]));
    getCompanies().then((c) => setCompanies(c as { id: string; name: string }[])).catch(() => setCompanies([]));
    return () => {
      if (streamRef.current) streamRef.current.close();
    };
  }, []);

  useEffect(() => {
    if (!selectedCompany && companies.length === 1) {
      setSelectedCompany(companies[0].id);
    }
  }, [companies, selectedCompany]);

  useEffect(() => {
    if (logRef.current) logRef.current.scrollTop = logRef.current.scrollHeight;
  }, [logs]);

  const addLog = (msg: string) =>
    setLogs((l) => [...l, { id: Date.now() + Math.random(), msg, ts: new Date().toLocaleTimeString() }]);

  const createAndSelectMachine = async () => {
    if (!selectedCompany || !newMachine.name.trim()) return;
    setCreatingMachine(true);
    try {
      const created = await registerMachine({
        name: newMachine.name.trim(),
        manufacturer: newMachine.manufacturer.trim() || 'Unknown',
        model: newMachine.model.trim() || 'Unknown',
        serial_number: newMachine.serialNumber.trim() || undefined,
        company_id: selectedCompany,
      });
      setMachines((current) => [created as { id: string; name: string }, ...current] as { id: string; name: string; model?: string; status?: string; temperature?: number }[]);
      setSelectedMachine(created.id as string);
      setMachineMode('select');
      setNewMachine({ name: '', manufacturer: '', model: '', serialNumber: '' });
      addLog(`[System] Added machine ${created.name}`);
    } catch (err) {
      addLog(`[System] Failed to add machine`);
    } finally {
      setCreatingMachine(false);
    }
  };

  const connectStream = (id: number | string) => {
    if (streamRef.current) streamRef.current.close();
    const es = new EventSource(`${import.meta.env.VITE_API_URL || 'http://localhost:8000'}/diagnose/stream/${id}`);
    streamRef.current = es;

    es.addEventListener('agent_update', (event) => {
      const update = JSON.parse(event.data);
      if (update.agent_name === 'system' && update.status === 'log' && update.output) {
        addLog(update.output);
        return;
      }
      if (update.agent_name && AGENT_META[update.agent_name]) {
        setAgentStates((current) => ({
          ...current,
          [update.agent_name]: update.status === 'completed' ? 'done' : update.status === 'running' ? 'running' : 'idle',
        }));
        if (update.output) addLog(`[${update.agent_name}] ${update.status}: ${update.output}`);
        return;
      }
      if (update.status === 'complete') {
        es.close();
        setRunState('done');
        setResultSummary(update.result);
        addLog('[System] Diagnosis complete');
      }
      if (update.status === 'failed') {
        es.close();
        setRunState('idle');
        addLog(`[System] ERROR: ${update.error || 'Diagnosis failed'}`);
      }
    });

    es.onerror = () => {
      addLog('[System] Stream connection lost.');
    };
  };

  const handleGenerateReport = async (result: Record<string, unknown>) => {
    if (!result || !selectedMachine) return;
    setGeneratingReport(true);
    try {
      const machine = machines.find((x) => x.id === selectedMachine);
      const report = await createReport({
        title: `Diagnosis Report - ${machine?.name || selectedMachine}`,
        diagnosis: (result.diagnosis as string) || 'No diagnosis available',
        severity: (result.severity as string) || 'Unknown',
        confidence: result.confidence || 0,
        summary: (result.diagnosis as string) || 'Diagnosis complete',
        machineName: machine?.name || selectedMachine,
        machineId: selectedMachine,
        details: JSON.stringify(result, null, 2),
      });
      setGeneratedReport(report);
      toast('Report generated.', { type: 'success' });
    } catch {
      toast('Report generation failed.', { type: 'error' });
    } finally {
      setGeneratingReport(false);
    }
  };

  const handleDownloadReport = async () => {
    if (!generatedReport?.id) return;
    try {
      const blob = await downloadReport(generatedReport.id as string);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = generatedReport.filename || `report_${generatedReport.id}.pdf`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
      toast('Report downloaded.', { type: 'success' });
    } catch {
      toast('Download failed.', { type: 'error' });
    }
  };

  const startDiagnosisRun = async () => {
    if (!selectedCompany || !selectedMachine || !query.trim()) return;
    setRunState('running');
    setLogs([]);
    setAgentStates({});
    setResultSummary(null);
    setGeneratedReport(null);
    addLog('[System] Initiating Diagnostic Swarm...');

    try {
      const { diagnosis_id } = await startDiagnosis({
        machineId: selectedMachine,
        query,
        equipmentType: machines.find((x) => x.id === selectedMachine)?.model,
        operatingConditions: selectedCompany,
      });
      setDiagnosisId(diagnosis_id as number);
      connectStream(diagnosis_id as number);
    } catch {
      setRunState('idle');
      addLog('[System] Failed to start diagnosis');
    }
  };

  const reset = () => {
    if (streamRef.current) streamRef.current.close();
    setRunState('idle');
    setAgentStates({});
    setLogs([]);
    setDiagnosisId(null);
    setResultSummary(null);
    setGeneratedReport(null);
  };

  const agentList = Object.keys(AGENT_META);
  const canStartDiagnosis = Boolean(selectedCompany && selectedMachine && query.trim());

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-foreground">Live Swarm Diagnosis</h1>
          <p className="text-sm text-muted-foreground">Multi-agent diagnostic intelligence — real-time analysis pipeline</p>
        </div>
        {runState !== 'idle' && (
          <div className="flex items-center gap-2 rounded-full bg-secondary px-3 py-1 text-xs font-medium text-muted-foreground">
            <span className="relative flex h-2 w-2">
              <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-green-400 opacity-75" />
              <span className="relative inline-flex h-2 w-2 rounded-full bg-green-500" />
            </span>
            {runState === 'running' ? `Processing (${agentList.filter((id) => agentStates[id] === 'done').length}/${agentList.length})` : 'Complete'}
          </div>
        )}
      </div>

      {runState === 'idle' && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="rounded-xl border border-border bg-card p-6 shadow-sm"
        >
          <h3 className="mb-4 text-sm font-semibold text-foreground">Initialize Diagnostic Swarm</h3>
          <div className="grid gap-4 sm:grid-cols-3">
            <div className="flex flex-col gap-1.5">
              <label className="text-sm font-medium text-muted-foreground">Select Company</label>
              <select
                value={selectedCompany}
                onChange={(e) => setSelectedCompany(e.target.value)}
                className="rounded-lg border border-border bg-input px-3 py-2 text-sm text-foreground"
              >
                <option value="">Choose a company...</option>
                {companies.map((c) => (
                  <option key={c.id} value={c.id}>{c.name}</option>
                ))}
              </select>
            </div>

            <div className="flex flex-col gap-1.5">
              <label className="text-sm font-medium text-muted-foreground">Machine</label>
              <div className="flex gap-1 rounded-lg bg-secondary p-0.5">
                <button
                  type="button"
                  onClick={() => setMachineMode('select')}
                  className={`flex-1 rounded-md px-3 py-1.5 text-xs font-medium transition-colors ${
                    machineMode === 'select' ? 'bg-card text-foreground shadow-sm' : 'text-muted-foreground'
                  }`}
                >
                  Select
                </button>
                <button
                  type="button"
                  onClick={() => setMachineMode('add')}
                  className={`flex-1 rounded-md px-3 py-1.5 text-xs font-medium transition-colors ${
                    machineMode === 'add' ? 'bg-card text-foreground shadow-sm' : 'text-muted-foreground'
                  }`}
                >
                  Add New
                </button>
              </div>
              {machineMode === 'select' ? (
                <select
                  value={selectedMachine}
                  onChange={(e) => setSelectedMachine(e.target.value)}
                  className="rounded-lg border border-border bg-input px-3 py-2 text-sm text-foreground"
                >
                  <option value="">Choose a machine...</option>
                  {machines.map((m) => (
                    <option key={m.id} value={m.id}>{m.id} — {m.name}</option>
                  ))}
                </select>
              ) : (
                <div className="space-y-2">
                  <Input
                    value={newMachine.name}
                    onChange={(e) => setNewMachine((prev) => ({ ...prev, name: e.target.value }))}
                    placeholder="Machine name"
                  />
                  <div className="grid grid-cols-2 gap-2">
                    <Input
                      value={newMachine.manufacturer}
                      onChange={(e) => setNewMachine((prev) => ({ ...prev, manufacturer: e.target.value }))}
                      placeholder="Manufacturer"
                    />
                    <Input
                      value={newMachine.model}
                      onChange={(e) => setNewMachine((prev) => ({ ...prev, model: e.target.value }))}
                      placeholder="Model"
                    />
                  </div>
                  <Input
                    value={newMachine.serialNumber}
                    onChange={(e) => setNewMachine((prev) => ({ ...prev, serialNumber: e.target.value }))}
                    placeholder="Serial number"
                  />
                  <Button
                    size="sm"
                    className="w-full"
                    disabled={!selectedCompany || !newMachine.name.trim() || creatingMachine}
                    onClick={createAndSelectMachine}
                  >
                    {creatingMachine ? 'Adding...' : 'Add Machine'}
                  </Button>
                  {!selectedCompany && (
                    <p className="text-xs text-muted-foreground">Select a company before adding a machine.</p>
                  )}
                </div>
              )}
            </div>

            <div className="flex flex-col gap-1.5">
              <label className="text-sm font-medium text-muted-foreground">Describe the Problem</label>
              <TextArea
                rows={4}
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Describe symptoms: vibration, overheating, noise, unexpected stops..."
              />
            </div>
          </div>
          <Button className="mt-4" disabled={!canStartDiagnosis} onClick={startDiagnosisRun}>
            <Zap size={18} /> Initialize Swarm Diagnosis
          </Button>
        </motion.div>
      )}

      {runState !== 'idle' && (
        <DiagnosisProgress
          agentStates={agentStates}
          logs={logs}
          logsEndRef={logRef as React.RefObject<HTMLDivElement>}
          runState={runState}
          resultSummary={resultSummary}
          onReset={reset}
          onDownload={handleDownloadReport}
          generatingReport={generatingReport}
        />
      )}
    </div>
  );
}
