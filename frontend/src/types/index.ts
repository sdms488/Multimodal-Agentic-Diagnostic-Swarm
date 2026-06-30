export interface User {
  id: string;
  name: string;
  email: string;
  role: string;
  department: string;
  status: 'Active' | 'Inactive';
  lastLogin: string;
  avatar: string | null;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface Machine {
  id: string;
  name: string;
  equipment_type?: string;
  manufacturer?: string;
  model?: string;
  serial_number?: string;
  location?: string;
  operating_conditions?: string;
  company_id?: number;
  department?: string;
  status: 'Healthy' | 'Warning' | 'Critical';
  healthScore: number;
  voltage: number;
  current: number;
  rpm: number;
  temperature: number;
  maintenanceInterval: string;
  lastMaintenance: string;
  nextMaintenance: string;
  predictedFailure: string;
  rul: number;
  failureProbability: number;
  currentFault?: string | null;
  photoUrl?: string | null;
  department_head?: string;
  operatingHours: number;
  warranty: string;
  installationDate: string;
  created_at?: string;
}

export interface MachineCreate {
  name: string;
  equipment_type?: string;
  manufacturer?: string;
  model?: string;
  serial_number?: string;
  location?: string;
  operating_conditions?: string;
  company_id?: number;
}

export interface DiagnosisRequest {
  machineId: string;
  query: string;
  imagePath?: string;
  videoPath?: string;
  equipmentType?: string;
  operatingConditions?: string;
}

export interface DiagnosisResult {
  id: string;
  machineId: string;
  machineName: string;
  date: string;
  confidence: number;
  severity: string;
  diagnosis: string;
  rootCause: string;
  repairProcedure: string;
  safetyInstructions: string;
  maintenancePlan: string;
  predictedFailure: string;
  rul: number;
  healthScore: number;
  spareParts: SparePart[];
  agentTimeline: AgentTimelineEntry[];
}

export interface SparePart {
  partId: string;
  name: string;
  quantity: number;
  inStock: boolean;
}

export interface AgentTimelineEntry {
  agent: string;
  stage: number;
  result: string;
  duration: number;
  status: 'completed' | 'running' | 'failed' | 'pending';
}

export interface Alert {
  id: string;
  machineId: string;
  machineName: string;
  severity: 'Critical' | 'Warning' | 'Healthy';
  message: string;
  timestamp: string;
  dismissed: boolean;
}

export interface Activity {
  id: string;
  type: 'diagnosis' | 'upload' | 'report' | 'maintenance' | 'registration';
  title: string;
  description: string;
  machineId: string | null;
  timestamp: string;
  user: string;
  icon: string;
}

export interface Report {
  id: string;
  name: string;
  machineId: string | null;
  machineName: string;
  date: string;
  type: string;
  author: string;
  status: string;
  size: string;
}

export interface MaintenanceRecord {
  id: string;
  machineId: string;
  type: 'Preventive' | 'Corrective';
  date: string;
  technician: string;
  description: string;
  outcome: string;
  hoursSpent: number;
}

export interface Company {
  id: string;
  name: string;
  industry: string;
  plan: string;
  machines: number;
  users: number;
  status: string;
  createdAt: string;
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
  sources?: string[];
  confidence?: number;
}

export interface ChatAskRequest {
  machine_id?: string;
  question: string;
  session_id?: string;
}

export interface ChatAskResponse {
  answer: string;
  sources: string[];
  confidence: number;
}

export interface PredictionRequest {
  machine_id: string;
  prediction_type?: string;
}

export interface PredictionResponse {
  prediction_id: number;
  machine_id: string;
  prediction_type: string;
  result: Record<string, unknown>;
  confidence: number;
  created_at: string | null;
}

export interface UploadedFile {
  file: File;
  progress: number;
  status: 'pending' | 'uploading' | 'done' | 'error';
  error?: string;
}

export interface HealthResponse {
  status: string;
  version: string;
  agents_loaded: number;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
}

export type AgentName =
  | 'vision'
  | 'video'
  | 'retrieval'
  | 'mechanical'
  | 'electrical'
  | 'safety'
  | 'maintenance'
  | 'consensus'
  | 'report';

export const AGENT_META: Record<AgentName, { name: string; color: string }> = {
  vision: { name: 'Vision Agent', color: '#A8C8EC' },
  video: { name: 'Video Agent', color: '#C9C5F0' },
  retrieval: { name: 'Retrieval Agent', color: '#A8E6C1' },
  mechanical: { name: 'Mechanical Agent', color: '#F5D9A8' },
  electrical: { name: 'Electrical Agent', color: '#F5D9A8' },
  safety: { name: 'Safety Agent', color: '#F2B8C2' },
  maintenance: { name: 'Maintenance Agent', color: '#C4B5FD' },
  consensus: { name: 'Consensus Agent', color: '#93C5FD' },
  report: { name: 'Report Agent', color: '#A7F3D0' },
};
