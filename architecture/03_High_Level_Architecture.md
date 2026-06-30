# High Level Architecture

## System Overview

The Multimodal Agentic Diagnostic Swarm (MADS) follows a multi-agent architecture where specialized AI agents collaborate to diagnose machinery faults using images and technical documentation.

---

## Architecture Diagram

```text
Technician
    │
    ▼
┌──────────────────┐
│   FastAPI API    │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Supervisor Agent │
└───┬────┬────┬────┘
    │    │    │
    ▼    ▼    ▼

Vision Agent
     │
     ▼

Retrieval Agent
     │
     ▼

Reasoning Agent
     │
     ▼

Report Agent
     │
     ▼

Repair Report
```

---

## Components

### FastAPI Layer

Responsibilities:

* Receive image uploads
* Receive text queries
* Route requests to agents
* Return structured reports

### Supervisor Agent

Responsibilities:

* Coordinate all agents
* Manage workflow execution
* Handle failures

### Vision Agent

Responsibilities:

* Analyze machinery images
* Detect components
* Detect anomalies

Model:

* MiniCPM-V 2.6

### Retrieval Agent

Responsibilities:

* Search local manuals
* Retrieve relevant chunks

Technology:

* FAISS
* BGE Small Embeddings

### Reasoning Agent

Responsibilities:

* Perform root cause analysis
* Correlate evidence

Model:

* Qwen3 4B

### Report Agent

Responsibilities:

* Generate repair steps
* Generate safety instructions

Model:

* Qwen3 4B

---

## Data Storage

### Manuals

Stores:

* PDF Manuals
* SOP Documents
* Repair Guides

### Vector Database

Stores:

* Document Embeddings
* Retrieval Indexes

Technology:

* FAISS

### Local Reports

Stores:

* Generated Reports
* Session History

```
```
