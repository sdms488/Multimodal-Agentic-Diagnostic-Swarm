# Architecture Documentation
## Multimodal Agentic Diagnostic Swarm

---

## 1. System Design

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              Client Tier                                    │
│                    React SPA (TypeScript + Tailwind)                         │
│                                                                              │
│  ┌─────────────┐  ┌─────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │  Dashboard  │  │  Diagnosis  │  │   Reports    │  │  Fleet Analytics │  │
│  │   Page      │  │    Page     │  │    Page      │  │      Page        │  │
│  └─────────────┘  └─────────────┘  └──────────────┘  └──────────────────┘  │
└───────────────────────────────────┬─────────────────────────────────────────┘
                                    │ HTTPS (REST/WebSocket)
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           Gateway Tier                                       │
│                            Nginx Reverse Proxy                               │
│     ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────────────┐   │
│     │   SSL/TLS   │  │  Load Bal.  │  │        Static File Serving       │   │
│     │ Termination │  │  (optional) │  │   (frontend/dist assets)        │   │
│     └─────────────┘  └─────────────┘  └─────────────────────────────────┘   │
└───────────────────────────────────┬─────────────────────────────────────────┘
                                    │ HTTP
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           API Tier                                           │
│                         FastAPI Application                                  │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                          Middleware Layer                            │   │
│  │  CORS │ Auth (JWT) │ Logging (structlog) │ Rate Limiting │ Errors   │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                   │                                         │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                           Route Layer                                │   │
│  │  /machines │ /upload │ /diagnose │ /reports │ /predictions │ /ws    │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                   │                                         │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                        Service Layer                                 │   │
│  │  MachineService │ UploadService │ DiagnosticService │ ReportService  │   │
│  │  PredictionService │ AuthService │ VectorStoreService                │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
└───────────────────────────────────┬─────────────────────────────────────────┘
                                    │
            ┌───────────────────────┼───────────────────────┐
            │                       │                       │
            ▼                       ▼                       ▼
┌───────────────────┐   ┌──────────────────┐   ┌─────────────────────────┐
│   Data Tier       │   │   Cache Tier     │   │   External Services     │
│                   │   │                   │   │                         │
│  ┌─────────────┐  │   │  ┌─────────────┐ │   │  ┌──────────────────┐  │
│  │ PostgreSQL  │  │   │  │    Redis    │ │   │  │ Google Gemini    │  │
│  │   16        │  │   │  │     7       │ │   │  │   API            │  │
│  │             │  │   │  │             │ │   │  │  • gemini-2.5-   │  │
│  │ • machines  │  │   │  │ • sessions  │ │   │  │    flash         │  │
│  │ • diagnoses │  │   │  │ • job queue │ │   │  │  • gemini-2.5-   │  │
│  │ • history   │  │   │  │ • cache     │ │   │  │    pro           │  │
│  │ • reports   │  │   │  │ • rate lim  │ │   │  │  • embeddings    │  │
│  │ • users     │  │   │  │             │ │   │  └──────────────────┘  │
│  └─────────────┘  │   │  └─────────────┘ │   │                         │
│                   │   │                  │   │                         │
│  ┌─────────────┐  │   │                  │   │                         │
│  │  FAISS CPU  │  │   │                  │   │                         │
│  │  (Local)    │  │   │                  │   │                         │
│  │             │  │   │                  │   │                         │
│  │ • index     │  │   │                  │   │                         │
│  │ • metadata  │  │   │                  │   │                         │
│  └─────────────┘  │   │                  │   │                         │
└───────────────────┘   └──────────────────┘   └─────────────────────────┘
                                    │
                                    ▼
                    ┌───────────────────────────────┐
                    │     LangGraph State Machine   │
                    │                               │
                    │    Supervisor + 11 Agents     │
                    │                               │
                    │    Checkpointing: SQLite      │
                    └───────────────────────────────┘
```

---

## 2. LangGraph State Machine

### State Definition

```python
class DiagnosticState(TypedDict):
    machine_id: str
    input_files: Dict[str, List[str]]  # images, videos, manuals
    user_query: Optional[str]
    
    # Agent outputs (populated in parallel)
    vision_results: Optional[Dict]
    video_results: Optional[Dict]
    ocr_results: Optional[Dict]
    retrieval_context: Optional[Dict]
    memory_context: Optional[Dict]
    
    # Expert analysis (populated after input agents)
    mechanical_findings: Optional[Dict]
    electrical_findings: Optional[Dict]
    safety_findings: Optional[Dict]
    maintenance_findings: Optional[Dict]
    
    # Final outputs
    consensus_diagnosis: Optional[Dict]
    report_path: Optional[str]
    health_score: Optional[float]
    confidence: Optional[float]
    
    # Metadata
    status: str
    current_stage: str
    errors: List[str]
```

### Graph Flow

```python
from langgraph.graph import StateGraph, END

builder = StateGraph(DiagnosticState)

# Define nodes
builder.add_node("supervisor", supervisor_agent)
builder.add_node("vision", vision_agent)
builder.add_node("video", video_agent)
builder.add_node("ocr", ocr_agent)
builder.add_node("retrieval", retrieval_agent)
builder.add_node("memory", memory_agent)
builder.add_node("mechanical", mechanical_agent)
builder.add_node("electrical", electrical_agent)
builder.add_node("safety", safety_agent)
builder.add_node("maintenance", maintenance_agent)
builder.add_node("consensus", consensus_agent)
builder.add_node("report", report_agent)

# Set entry point
builder.set_entry_point("supervisor")

# Supervisor branches to all input agents in parallel
builder.add_conditional_edges(
    "supervisor",
    lambda state: state["current_stage"],
    {
        "input_analysis": ["vision", "video", "ocr", "retrieval", "memory"],
        "expert_analysis": ["mechanical", "electrical", "safety", "maintenance"],
        "consolidation": ["consensus"],
        "reporting": ["report"],
    },
)

# All parallel branches converge to next stage
builder.add_edge("vision", "supervisor")
builder.add_edge("video", "supervisor")
builder.add_edge("ocr", "supervisor")
builder.add_edge("retrieval", "supervisor")
builder.add_edge("memory", "supervisor")

# Expert agents converge to consensus
builder.add_edge("mechanical", "consensus")
builder.add_edge("electrical", "consensus")
builder.add_edge("safety", "consensus")
builder.add_edge("maintenance", "consensus")

# Report generation and end
builder.add_edge("consensus", "report")
builder.add_edge("report", END)
```

### Execution Timeline

```
Time    Event
----    -----
0ms     Supervisor receives diagnosis request
        │
10ms    ├── Vision Agent: Analyze images (parallel)
        ├── Video Agent: Extract frames (parallel)
        ├── OCR Agent: Extract text (parallel)
        ├── Retrieval Agent: FAISS search (parallel)
        └── Memory Agent: Load history (parallel)
        │
500ms   All input agents complete
        │
510ms   ├── Mechanical Agent: Analyze (parallel)
        ├── Electrical Agent: Analyze (parallel)
        ├── Safety Agent: Analyze (parallel)
        └── Maintenance Agent: Analyze (parallel)
        │
3000ms  All expert agents complete
        │
3010ms  Consensus Agent: Aggregate findings
        │
3020ms  Report Agent: Generate PDF
        │
3500ms  Diagnosis complete, response returned
```

### Agent Communication Pattern

```python
# Each agent receives the full state and updates its section
# Supervisor coordinates parallel execution via LangGraph

@agent
async def vision_agent(state: DiagnosticState) -> Dict:
    images = state["input_files"].get("images", [])
    
    results = []
    for img_path in images:
        response = await gemini_client.generate_content([
            VISION_PROMPT,
            img_path,
        ])
        results.append({
            "path": img_path,
            "analysis": response.text,
            "detected_objects": parse_objects(response),
        })
    
    return {"vision_results": {"analyses": results}}
```

---

## 3. Agent Descriptions

### 3.1 Supervisor Agent
**Role**: Orchestrates the entire diagnostic pipeline  
**Model**: gemini-2.5-flash (fast routing)  
**Responsibilities**:
- Parses user request and input files
- Determines which input agents to activate
- Coordinates parallel execution of input and expert agents
- Manages error handling and retry logic
- Routes to consensus when all expert agents complete
- Tracks overall diagnosis status and progress

**Input**: Raw user query, uploaded files  
**Output**: Routing decisions, aggregated state

### 3.2 Vision Agent
**Role**: Computer vision analysis of machine images  
**Model**: gemini-2.5-flash (multimodal)  
**Responsibilities**:
- Detects machine components and their condition
- Identifies visible wear, damage, or anomalies
- Recognizes component models and manufacturer markings
- Generates bounding boxes for problem areas
- Extracts text from labels and stickers (fallback OCR)

**Input**: List of image file paths  
**Output**: Component detection, anomaly flags, visual observations

### 3.3 Video Agent
**Role**: Temporal video analysis  
**Model**: gemini-2.5-flash (frame-by-frame)  
**Responsibilities**:
- Extracts key frames from uploaded videos
- Analyzes motion patterns and operational behavior
- Detects abnormal vibrations or movements
- Identifies intermittent faults visible in motion

**Input**: List of video file paths  
**Output**: Frame analysis, motion observations, temporal patterns

### 3.4 OCR Agent
**Role**: Text extraction from images and PDFs  
**Model**: gemini-2.5-flash (Vision) + text parsing  
**Responsibilities**:
- Extracts text from control panels, labels, nameplates
- Parses serial numbers, model numbers, manufacturing dates
- Extracts error codes from display screens
- Identifies warning labels and safety markings

**Input**: Images with text content  
**Output**: Extracted text, structured data (serial/model numbers)

### 3.5 Retrieval Agent
**Role**: Semantic search in technical manuals  
**Model**: text-embedding-004 (embeddings) + FAISS  
**Responsibilities**:
- Embeds user query and diagnosis context
- Searches FAISS index for relevant manual sections
- Ranks results by semantic similarity
- Returns top-k chunks with source metadata

**Input**: Query text, machine model  
**Output**: Relevant manual excerpts, page references, troubleshooting steps

### 3.6 Memory Agent
**Role**: Historical context retrieval  
**Model**: N/A (database lookup)  
**Responsibilities**:
- Loads machine installation and service history
- Retrieves previous diagnoses for similar issues
- Identifies recurring failure patterns
- Provides maintenance record context

**Input**: Machine ID  
**Output**: Historical diagnoses, maintenance timeline, recurring issues

### 3.7 Mechanical Agent
**Role**: Mechanical systems analysis  
**Model**: gemini-2.5-pro (reasoning)  
**Responsibilities**:
- Analyzes mechanical wear patterns
- Identifies bearing, gear, shaft, and coupling issues
- Evaluates lubrication and cooling systems
- Assesses structural integrity
- Recommends mechanical interventions

**Input**: Vision results, Memory context, Manual excerpts  
**Output**: Mechanical fault identification, severity, recommendations

### 3.8 Electrical Agent
**Role**: Electrical systems analysis  
**Model**: gemini-2.5-pro (reasoning)  
**Responsibilities**:
- Diagnoses electrical component failures
- Identifies wiring, motor, and control system issues
- Analyzes power quality and voltage irregularities
- Evaluates sensor and actuator health

**Input**: Vision results, OCR results, Memory context  
**Output**: Electrical fault identification, severity, recommendations

### 3.9 Safety Agent
**Role**: Safety and compliance analysis  
**Model**: gemini-2.5-pro (reasoning)  
**Responsibilities**:
- Identifies immediate safety hazards
- Checks compliance with safety standards
- Recommends lockout/tagout procedures
- Flags PPE requirements for maintenance

**Input**: All agent outputs, Manual excerpts  
**Output**: Safety hazards, compliance gaps, required procedures

### 3.10 Maintenance Agent
**Role**: Maintenance planning and scheduling  
**Model**: gemini-2.5-pro (reasoning)  
**Responsibilities**:
- Generates prioritized maintenance task lists
- Estimates task duration and required parts
- Schedules maintenance windows
- Identifies preventive measures

**Input**: Mechanical/Electrical findings, History  
**Output**: Maintenance plan, task list, parts needed, timeline

### 3.11 Consensus Agent
**Role**: Evidence aggregation and conflict resolution  
**Model**: gemini-2.5-pro (reasoning)  
**Responsibilities**:
- Aggregates findings from all expert agents
- Resolves conflicting diagnoses
- Calculates weighted confidence scores
- Generates unified root cause assessment
- Produces overall health score (0-100)

**Input**: All expert agent outputs  
**Output**: Unified diagnosis, health score, confidence level, root cause

### 3.12 Report Agent
**Role**: PDF report generation  
**Model**: N/A (structured data → ReportLab)  
**Responsibilities**:
- Generates technician PDF with detailed findings
- Creates executive summary for management
- Includes image annotations and diagrams
- Formats recommendations with priorities
- Stores report metadata in database

**Input**: Consensus diagnosis, all findings  
**Output**: PDF file path, report metadata

---

## 4. Database Schema

### ER Diagram

```
┌──────────────┐       ┌──────────────┐       ┌──────────────┐
│   Company    │       │    User      │       │   Machine    │
├──────────────┤       ├──────────────┤       ├──────────────┤
│ id (PK)      │──┐    │ id (PK)      │──┐    │ id (PK)      │
│ name         │  └──┐ │ company_id   │  │    │ company_id   │
│ created_at   │    └─►│ (FK)         │  └───►│ (FK)         │
└──────────────┘       │ email        │       │ name         │
                       │ hashed_pass  │       │ model        │
                       │ role         │       │ serial_no    │
                       └──────────────┘       │ install_date │
                                             │ location     │
                                             │ status       │
                                             └──────┬───────┘
                                                    │ 1
                                                    │
┌──────────────┐       ┌──────────────┐       ┌───┴──────────┐
│    Manual    │       │  Diagnosis   │       │ DiagnosisStep│
├──────────────┤       ├──────────────┤       ├──────────────┤
│ id (PK)      │──┐    │ id (PK)      │──┐    │ id (PK)      │
│ machine_id   │  │    │ machine_id   │  │    │ diagnosis_id │
│ (FK)         │  │    │ (FK)         │  └───►│ (FK)         │
│ filename     │  │    │ status       │       │ agent_name   │
│ file_path    │  │    │ health_score │       │ input_data   │
│ vector_idx   │  │    │ confidence   │       │ output_data  │
│ uploaded_at  │  │    │ created_at   │       │ duration_ms  │
└──────────────┘  │    │ completed_at │       │ error        │
                  │    └──────────────┘       └──────────────┘
                  │
┌──────────────┐  │    ┌──────────────┐       ┌──────────────┐
│  Prediction  │  │    │  Maintenance │       │    Report    │
├──────────────┤  │    │   Record     │       ├──────────────┤
│ id (PK)      │  │    ├──────────────┤       │ id (PK)      │
│ machine_id   │  │    │ id (PK)      │       │ diagnosis_id │
│ (FK)         │  │    │ machine_id   │       │ (FK)         │
│ failure_type │  │    │ (FK)         │       │ file_path    │
│ probability  │  │    │ task_desc    │       │ report_type  │
│ recommended  │  │    │ scheduled_at │       │ generated_at │
│ action       │  │    │ completed_at │       └──────────────┘
│ created_at   │  │    └──────────────┘
└──────────────┘  │
                  └──────────────────────────────────┘
                     (Machine relates to all diagnostics)
```

### Table Definitions

```sql
-- Companies (multi-tenant)
CREATE TABLE companies (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Users
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    company_id INT REFERENCES companies(id),
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(255),
    role VARCHAR(50) DEFAULT 'technician',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Machines
CREATE TABLE machines (
    id SERIAL PRIMARY KEY,
    company_id INT REFERENCES companies(id),
    name VARCHAR(255) NOT NULL,
    model VARCHAR(255),
    serial_number VARCHAR(255) UNIQUE,
    install_date DATE,
    location VARCHAR(255),
    status VARCHAR(50) DEFAULT 'active',
    last_diagnosis_at TIMESTAMP,
    health_score FLOAT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Manuals
CREATE TABLE manuals (
    id SERIAL PRIMARY KEY,
    machine_id INT REFERENCES machines(id) ON DELETE CASCADE,
    filename VARCHAR(255) NOT NULL,
    file_path VARCHAR(512) NOT NULL,
    vector_index_path VARCHAR(512),
    page_count INT,
    uploaded_at TIMESTAMP DEFAULT NOW()
);

-- Diagnoses
CREATE TABLE diagnoses (
    id SERIAL PRIMARY KEY,
    machine_id INT REFERENCES machines(id),
    user_id INT REFERENCES users(id),
    status VARCHAR(50) DEFAULT 'pending',
    health_score FLOAT,
    confidence FLOAT,
    input_files JSONB,
    summary TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    completed_at TIMESTAMP
);

-- Diagnosis Steps (agent execution log)
CREATE TABLE diagnosis_steps (
    id SERIAL PRIMARY KEY,
    diagnosis_id INT REFERENCES diagnoses(id) ON DELETE CASCADE,
    agent_name VARCHAR(100) NOT NULL,
    input_data JSONB,
    output_data JSONB,
    duration_ms INT,
    error TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Predictions
CREATE TABLE predictions (
    id SERIAL PRIMARY KEY,
    machine_id INT REFERENCES machines(id),
    diagnosis_id INT REFERENCES diagnoses(id),
    failure_type VARCHAR(255),
    probability FLOAT,
    recommended_action TEXT,
    estimated_remaining_life_days INT,
    confidence FLOAT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Maintenance Records
CREATE TABLE maintenance_records (
    id SERIAL PRIMARY KEY,
    machine_id INT REFERENCES machines(id),
    diagnosis_id INT REFERENCES diagnoses(id),
    task_description TEXT NOT NULL,
    priority VARCHAR(50) DEFAULT 'medium',
    scheduled_at TIMESTAMP,
    completed_at TIMESTAMP,
    technician_notes TEXT,
    parts_used JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Reports
CREATE TABLE reports (
    id SERIAL PRIMARY KEY,
    diagnosis_id INT REFERENCES diagnoses(id) ON DELETE CASCADE,
    file_path VARCHAR(512) NOT NULL,
    report_type VARCHAR(50) NOT NULL,
    generated_at TIMESTAMP DEFAULT NOW()
);
```

---

## 5. RAG Pipeline

### Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          RAG PIPELINE ARCHITECTURE                          │
└─────────────────────────────────────────────────────────────────────────────┘

  Phase 1: Ingestion
  ─────────────────
  PDF Upload
       │
       ▼
  PyMuPDF
  ┌──────────────────────────────────────────────┐
  │ 1. Extract all text per page                    │
  │ 2. Preserve page numbers and structure          │
  │ 3. Filter headers/footers                       │
  └───────────────┬──────────────────────────────┘
                  │ Raw text + page numbers
                  ▼
  Chunking Strategy
  ┌──────────────────────────────────────────────┐
  │ • Chunk size: 1000 characters                   │
  │ • Overlap: 200 characters                       │
  │ • Separators: "\n\n", ".", "?", "!"             │
  │ • Metadata: {page, source, chunk_idx}           │
  └───────────────┬──────────────────────────────┘
                  │ Text chunks
                  ▼

  Phase 2: Embedding
  ──────────────────
  Gemini Embedding API
  ┌──────────────────────────────────────────────┐
  │ • Model: text-embedding-004                     │
  │ • Dimensions: 768                               │
  │ • Batch size: 100                               │
  │ • Rate limit: 1500 RPM                          │
  └───────────────┬──────────────────────────────┘
                  │ 768-dim vectors
                  ▼
  FAISS Index
  ┌──────────────────────────────────────────────┐
  │ • Index type: IndexFlatL2                       │
  │ • Normalization: L2 (cosine similarity)          │
  │ • Storage: ./data/vector_store/index.faiss      │
  │ • Metadata: JSON sidecar                        │
  └───────────────┬──────────────────────────────┘
                  │ Persistent index
                  ▼

  Phase 3: Retrieval
  ──────────────────
  User Query
       │
       ▼
  Query Embedding ──────► FAISS Search (top-k=5)
       │                         │
       │                         ▼
       │                  Score + Rank chunks
       │                         │
       │                         ▼
       │                  Return: chunks + metadata
       │                         │
       ▼                         ▼
  Context Window           LLM Prompt Construction
  ┌──────────────────────────────────────────────┐
  │ System: You are a technical assistant.          │
  │ Context: [Retrieved chunks]                     │
  │ User: [Query]                                   │
  └───────────────┬──────────────────────────────┘
                  │ Enriched response
                  ▼
```

### Chunking Implementation

```python
def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        
        # Try to break at sentence boundary
        if end < len(text):
            last_period = chunk.rfind('.')
            last_newline = chunk.rfind('\n')
            break_point = max(last_period, last_newline)
            if break_point > chunk_size // 2:
                end = start + break_point + 1
                chunk = text[start:end]
        
        chunks.append(chunk.strip())
        start = end - overlap
    
    return chunks
```

### Embedding Pipeline

```python
async def embed_documents(texts: List[str]) -> List[List[float]]:
    """Batch embed documents using Gemini API."""
    BATCH_SIZE = 100
    
    all_embeddings = []
    for i in range(0, len(texts), BATCH_SIZE):
        batch = texts[i:i + BATCH_SIZE]
        
        result = await genai.embed_content_async(
            model="text-embedding-004",
            content=batch,
            task_type="retrieval_document",
        )
        
        embeddings = [item["values"] for item in result["embedding"]]
        all_embeddings.extend(embeddings)
    
    return all_embeddings
```

---

## 6. WebSocket Protocol

### Connection

```python
from fastapi import WebSocket

@app.websocket("/ws/diagnose/{diagnosis_id}")
async def websocket_diagnose(websocket: WebSocket, diagnosis_id: str):
    await websocket.accept()
    
    # Subscribe to diagnosis updates
    async for event in diagnosis_stream(diagnosis_id):
        await websocket.send_json(event)
```

### Event Types

```typescript
interface DiagnosisEvent {
  type: "agent_start" | "agent_progress" | "agent_complete" |
        "diagnosis_complete" | "error" | "heartbeat";
  agent?: string;
  message?: string;
  progress?: number;  // 0-100
  data?: any;
  timestamp: string;
}

// Example events:
{ type: "agent_start", agent: "vision", timestamp: "..." }
{ type: "agent_progress", agent: "vision", message: "Analyzing image 1/3", progress: 33, timestamp: "..." }
{ type: "agent_complete", agent: "vision", data: { findings: [...] }, timestamp: "..." }
{ type: "diagnosis_complete", data: { health_score: 72, confidence: 0.89 }, timestamp: "..." }
{ type: "error", agent: "video", message: "Failed to extract frames", timestamp: "..." }
```

---

## 7. Deployment Architecture

### Infrastructure Diagram

```
                        ┌──────────────────┐
                        │   Domain Name    │
                        │   (Route53/etc)  │
                        └────────┬─────────┘
                                 │ DNS
                                 ▼
                        ┌──────────────────┐
                        │   Nginx Proxy    │
                        │   (Port 80/443)  │
                        └────────┬─────────┘
                                 │
                    ┌────────────┴────────────┐
                    │                         │
                    ▼                         ▼
           ┌───────────────┐         ┌───────────────────┐
           │  Frontend     │         │    Backend API    │
           │  (Static)     │         │   (Uvicorn)       │
           │  Nginx serve  │         │  Port 8000        │
           └───────────────┘         └────────┬──────────┘
                                               │
                          ┌────────────────────┼────────────────────┐
                          │                    │                    │
                          ▼                    ▼                    ▼
                   ┌───────────────┐   ┌───────────────┐   ┌──────────────┐
                   │  PostgreSQL   │   │     Redis     │   │  FAISS / FS  │
                   │   (Primary)   │   │   (Cache)     │   │  (Local)     │
                   └───────────────┘   └───────────────┘   └──────────────┘
                          │
                   ┌──────┴──────┐
                   │             │
                   ▼             ▼
           ┌───────────┐   ┌────────────┐
           │  Replica   │   │  Backup    │
           │  (Read)    │   │  (Daily)   │
           └───────────┘   └────────────┘
```

### Deployment Options

| Option | Description | Best For |
|---------|-------------|----------|
| **Docker Compose** | Single-server deployment | Small teams, staging, dev |
| **Docker Swarm** | Multi-container orchestration | Production, HA |
| **Kubernetes** | Full orchestration | Enterprise, auto-scaling |
| **AWS ECS/Fargate** | Managed containers | AWS-native deployments |
| **GCP Cloud Run** | Serverless containers | Event-driven, scale-to-zero |

### Environment Profiles

| Profile | Purpose | Key Differences |
|---------|---------|-----------------|
| `local` | Development | Debug=True, SQLite, single worker |
| `staging` | Pre-production | Debug=False, PostgreSQL, staging data |
| `production` | Live | Full security, Redis, FAISS, workers>1 |

### Monitoring

```yaml
# Prometheus metrics endpoint
/metrics
  - http_requests_total
  - http_request_duration_seconds
  - diagnosis_duration_seconds
  - agent_execution_duration_seconds
  - faiss_query_duration_seconds
  - gemini_api_requests_total
  - active_diagnoses
```

### Health Checks

| Service | Endpoint | Check |
|---------|----------|-------|
| Backend | `/health` | FastAPI health + DB connectivity |
| Frontend | `/` | Nginx static file serving |
| PostgreSQL | `pg_isready` | Database accepting connections |
| Redis | `redis-cli ping` | Cache responding |
| Nginx | `/` | Proxy responding |
| FAISS | N/A (filesystem) | Check index file exists |

---

## 8. Data Flow

### Diagnosis Flow

```python
# 1. Client sends diagnosis request
POST /diagnose
{
  "machine_id": "abc123",
  "query": "Machine making unusual noise",
  "files": ["image1.jpg", "video1.mp4"]
}

# 2. Backend creates diagnosis record
INSERT INTO diagnoses (machine_id, status) VALUES (?, 'pending')

# 3. LangGraph workflow starts
#    supervisor → input agents (parallel)
#    input agents → expert agents (parallel)
#    expert agents → consensus → report

# 4. Real-time updates via WebSocket
ws://localhost:8000/ws/diagnose/{diagnosis_id}

# 5. Final response
{
  "diagnosis_id": "abc123",
  "status": "completed",
  "health_score": 72,
  "confidence": 0.89,
  "report_url": "/reports/abc123.pdf",
  "findings": [...]
}
```

### Upload Flow

```python
# 1. Upload manual PDF
POST /upload/manual/{machine_id}
multipart/form-data: file

# 2. Backend saves to /app/data/uploads/
# 3. PyMuPDF extracts text
# 4. Text chunked and embedded
# 5. FAISS index updated
# 6. Manual record created in DB
```

---

## 9. Security & Compliance

### Authentication Flow

```python
# 1. User login
POST /auth/login
{
  "email": "tech@factory.com",
  "password": "••••••••"
}

# 2. Backend verifies credentials (bcrypt)
# 3. JWT token issued (30min expiry)
{
  "access_token": "eyJ...",
  "token_type": "bearer"
}

# 4. Subsequent requests include token
Authorization: Bearer eyJ...

# 5. Backend validates token on each request
```

### Data Residency

- All data stored in application-managed volumes
- No telemetry sent to external services except Gemini API
- Gemini API calls use only diagnostic data (no PII by default)
- User data isolated by `company_id` for multi-tenancy

---

*Document Version: 1.0 - 2026-06-30*
