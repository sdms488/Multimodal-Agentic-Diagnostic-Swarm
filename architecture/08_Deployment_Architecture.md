# Deployment Architecture

## Overview

The system is deployed entirely on local hardware.

No cloud services are required.

---

# Deployment Diagram

```text id="2y9x5n"
Technician
     │
     ▼
Browser UI
     │
     ▼
FastAPI Backend
     │
     ▼
Supervisor Agent
     │
 ┌───┼──────────────┐
 │   │              │
 ▼   ▼              ▼

Vision Agent
Retrieval Agent
Reasoning Agent
Report Agent

     │
     ▼

Ollama
     │
     ▼

Local AI Models
```

---

# Ollama Layer

Purpose:

Run all AI models locally.

Models:

### Vision Model

```text id="opg2wl"
MiniCPM-V 2.6
```

### Reasoning Model

```text id="o7k4kg"
Qwen3 4B
```

### Embedding Model

```text id="a1zv5u"
BGE Small
```

---

# Local Storage

```text id="bg8bdf"
manuals/
uploads/
reports/
data/
```

---

# Docker Architecture

Containers:

```text id="ccs6zq"
Container 1
FastAPI

Container 2
Ollama

Container 3
Frontend

Container 4
FAISS Storage
```

---

# Runtime Flow

```text id="0n7i1r"
Image Upload
      │
      ▼
FastAPI
      │
      ▼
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
JSON Report
```

---

# Hardware Target

Laptop:

```text id="tvl18y"
Intel i5-8th Gen
16GB RAM
Linux
SSD Storage
```

Optimized Models:

```text id="uhc2l8"
MiniCPM-V 2.6
Qwen3 4B
BGE Small
```

---

# Future Deployment

Phase 1:

```text id="4t7m3q"
Single Laptop
```

Phase 2:

```text id="tn5t6f"
Local Server
```

Phase 3:

```text id="jx77x6"
Private Enterprise Cluster
```
