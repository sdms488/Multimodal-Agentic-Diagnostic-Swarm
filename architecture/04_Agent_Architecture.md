# Agent Architecture

## Multi-Agent Workflow

```text id="2nwpkk"
Image + Query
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
Final Repair Report
```

---

# Agent 1: Vision Agent

## Purpose

Analyze uploaded machinery images.

## Input

* Image
* User Query

## Output

```json
{
  "equipment_type": "",
  "components": [],
  "anomalies": [],
  "summary": ""
}
```

## Model

MiniCPM-V 2.6

---

# Agent 2: Retrieval Agent

## Purpose

Search local manuals and technical documents.

## Input

* Vision Output
* User Query

## Output

```json
{
  "documents": [],
  "sources": []
}
```

## Technology

* FAISS
* BGE Small Embeddings

---

# Agent 3: Reasoning Agent

## Purpose

Determine root cause.

## Input

* Vision Findings
* Retrieved Documents
* User Query

## Output

```json
{
  "root_cause": "",
  "severity": "",
  "confidence": 0.0
}
```

## Model

Qwen3 4B

---

# Agent 4: Report Agent

## Purpose

Generate repair guidance.

## Input

* Reasoning Output

## Output

```json
{
  "repair_steps": [],
  "tools_required": [],
  "warnings": []
}
```

## Model

Qwen3 4B

---

# Supervisor Agent

## Purpose

Control workflow.

Responsibilities:

* Call Vision Agent
* Call Retrieval Agent
* Call Reasoning Agent
* Call Report Agent
* Handle errors
* Return final report

```
```
