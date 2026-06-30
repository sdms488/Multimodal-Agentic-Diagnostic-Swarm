import {
  useQuery,
  useMutation,
  useQueryClient,
  type QueryFunctionContext,
} from '@tanstack/react-query';
import {
  getMachines,
  getMachineById,
  registerMachine,
  startDiagnosis,
  getDiagnosisById,
  getDiagnosisHistoryByMachine,
  uploadManual,
  uploadImage,
  uploadVideo,
  askQuestion,
  getReports,
  getReportById,
  downloadReport,
  getMaintenanceHistoryByMachine,
  getAlerts,
  getActivities,
  getDashboardTrends,
  getCompanies,
  getSettings,
  updateSettings,
  createReport,
  api,
} from '../services/api';
import type { Machine, Alert, Activity, Report, MaintenanceRecord, Company } from '../types';

export function useMachines() {
  return useQuery({
    queryKey: ['machines'],
    queryFn: async () => getMachines() as Promise<Machine[]>,
  });
}

export function useMachine(id?: string) {
  return useQuery({
    queryKey: ['machine', id],
    queryFn: async () => getMachineById(id as string) as Promise<Machine>,
    enabled: Boolean(id),
  });
}

export function useRegisterMachine() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (payload: Record<string, unknown>) => registerMachine(payload),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['machines'] }),
  });
}

export function useAlerts() {
  return useQuery({
    queryKey: ['alerts'],
    queryFn: async () => getAlerts() as Promise<Alert[]>,
  });
}

export function useActivities() {
  return useQuery({
    queryKey: ['activities'],
    queryFn: async () => getActivities() as Promise<Activity[]>,
  });
}

export function useReports() {
  return useQuery({
    queryKey: ['reports'],
    queryFn: async () => getReports() as Promise<Report[]>,
  });
}

export function useCompanies() {
  return useQuery({
    queryKey: ['companies'],
    queryFn: async () => getCompanies() as Promise<Company[]>,
  });
}

export function useMaintenanceHistory(machineId?: string) {
  return useQuery({
    queryKey: ['maintenance', machineId],
    queryFn: async () =>
      getMaintenanceHistoryByMachine(machineId as string) as Promise<Record<string, unknown>[]>,
    enabled: Boolean(machineId),
  });
}

export function useDiagnosisHistory(machineId?: string) {
  return useQuery({
    queryKey: ['diagnosis-history', machineId],
    queryFn: async () =>
      getDiagnosisHistoryByMachine(machineId as string) as Promise<unknown[]>,
    enabled: Boolean(machineId),
  });
}

export function useDiagnosis(id?: string) {
  return useQuery({
    queryKey: ['diagnosis', id],
    queryFn: async () => getDiagnosisById(id as string),
    enabled: Boolean(id),
  });
}

export function useUploadManual() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async ({
      file,
      machineId,
      onProgress,
    }: {
      file: File;
      machineId?: string;
      onProgress?: (pct: number) => void;
    }) => uploadManual(file, machineId, onProgress),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['machines'] }),
  });
}

export function useUploadImage() {
  return useMutation({
    mutationFn: async ({
      file,
      machineId,
      onProgress,
    }: {
      file: File;
      machineId?: string;
      onProgress?: (pct: number) => void;
    }) => uploadImage(file, machineId, onProgress),
  });
}

export function useUploadVideo() {
  return useMutation({
    mutationFn: async ({
      file,
      machineId,
      onProgress,
    }: {
      file: File;
      machineId?: string;
      onProgress?: (pct: number) => void;
    }) => uploadVideo(file, machineId, onProgress),
  });
}

export function useStartDiagnosis() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (payload: {
      machineId: string;
      query: string;
      imagePath?: string;
      videoPath?: string;
    }) => startDiagnosis(payload),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['diagnosis-history'] }),
  });
}

export function useAskQuestion() {
  return useMutation({
    mutationFn: ({
      diagnosisId,
      question,
      context,
    }: {
      diagnosisId: string;
      question: string;
      context?: string;
    }) => askQuestion(diagnosisId, question, context),
  });
}

export function useSettings() {
  return useQuery({
    queryKey: ['settings'],
    queryFn: async () => getSettings(),
  });
}

export function useDashboardTrends() {
  return useQuery({
    queryKey: ['dashboard', 'trends'],
    queryFn: async () => getDashboardTrends(),
  });
}

export function useCreateReport() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (payload: Record<string, unknown>) => createReport(payload),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['reports'] }),
  });
}

export function useReport(id?: string) {
  return useQuery({
    queryKey: ['report', id],
    queryFn: async () => getReportById(id as string),
    enabled: Boolean(id),
  });
}
