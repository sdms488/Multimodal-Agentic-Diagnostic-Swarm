# RAG Architecture

## Overview

The Retrieval-Augmented Generation (RAG) layer prevents hallucinations by grounding AI responses in local technical manuals and repair documentation.

All manuals remain local and are never sent to cloud services.

---

# RAG Workflow

```text id="x7q8ew"
PDF Manuals
      │
      ▼
Document Loader
      │
      ▼
Text Chunking
      │
      ▼
Embeddings
      │
      ▼
FAISS Vector Database
      │
      ▼
Similarity Search
      │
      ▼
Retrieved Chunks
      │
      ▼
Reasoning Agent
```

---

# Step 1: Document Ingestion

Supported Documents:

* PDF
* DOCX
* TXT

Examples:

* Equipment Manuals
* SOP Documents
* Maintenance Guides
* Repair Procedures

---

# Step 2: Document Chunking

Chunk Size:

```text id="3k1r63"
512 characters
```

Overlap:

```text id="ehdjlwm"
100 characters
```

Purpose:

* Improve retrieval accuracy
* Preserve context

---

# Step 3: Embeddings

Model:

```text id="2g7x3i"
BAAI/bge-small-en-v1.5
```

Purpose:

Convert text into vectors.

Example:

```text id="jwnmrk"
Bearing Failure
→ [0.21, 0.34, 0.89, ...]
```

---

# Step 4: Vector Database

Technology:

```text id="k34mtf"
FAISS
```

Stores:

* Document vectors
* Metadata
* Source references

---

# Step 5: Retrieval

Input:

* User Query
* Vision Agent Findings

Example Query:

```text id="0jygnd"
Centrifugal Pump
Oil Leakage
Bearing Noise
```

Output:

Top 5 relevant document chunks.

---

# Step 6: Grounded Reasoning

The Reasoning Agent receives:

* Visual Findings
* Retrieved Chunks
* User Query

Rules:

* Use retrieved evidence
* Do not invent procedures
* Cite retrieved sources

---

# Benefits

* Reduced hallucinations
* Local processing
* Higher accuracy
* Compliance friendly
* Offline operation
