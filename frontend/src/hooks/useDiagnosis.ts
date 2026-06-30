import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '../services/api';
import type { DiagnosisRequest, DiagnosisResult } from '../types';

export function useStartDiagnosis() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (payload: DiagnosisRequest) => {
      const { data } = await api.post('/diagnose', {
        machine_id: payload.machineId,
        query: payload.query,
        image_paths: payload.imagePath ? [payload.imagePath] : [],
        video_paths: payload.videoPath ? [payload.videoPath] : [],
        equipment_type: payload.equipmentType,
        operating_conditions: payload.operatingConditions,
      });
      return data as Promise<{ diagnosis_id: number | string }>;
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: ['diagnoses'] }),
  });
}

export function useDiagnosisStream(diagnosisId?: number | string) {
  return useQuery({
    queryKey: ['diagnosis', 'stream', diagnosisId],
    queryFn: async () => {
      if (!diagnosisId) return null;
      const { data } = await api.get(`/diagnose/${diagnosisId}`);
      return data;
    },
    enabled: Boolean(diagnosisId),
    refetchInterval: 2000,
  });
}

export function useDiagnosisHistory(machineId?: string) {
  return useQuery({
    queryKey: ['diagnoses', machineId],
    queryFn: async () => {
      if (!machineId) return [] as DiagnosisResult[];
      const { data } = await api.get(`/machines/${machineId}/diagnoses`);
      return data as Promise<DiagnosisResult[]>;
    },
    enabled: Boolean(machineId),
  });
}

export function useDownloadReport(id?: string) {
  return useMutation({
    mutationFn: async (reportId: string) => {
      const blob = await api.get(`/api/reports/${reportId}/download`, { responseType: 'blob' });
      return blob;
    },
  });
}
