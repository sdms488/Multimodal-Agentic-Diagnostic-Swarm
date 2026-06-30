# Technology Stack

## Frontend Layer

### Framework

Next.js

Purpose:

* User Interface
* File Upload
* Report Viewer

### Language

TypeScript

### Styling

Tailwind CSS

---

# Backend Layer

### Framework

FastAPI

Purpose:

* API Development
* Agent Orchestration
* File Handling

### Language

Python 3.12

---

# AI Layer

## Vision Agent

Model:

MiniCPM-V 2.6

Purpose:

* Image Analysis
* Equipment Detection
* Fault Detection

---

## Reasoning Agent

Model:

Qwen3 4B

Purpose:

* Root Cause Analysis
* Technical Reasoning

---

## Report Agent

Model:

Qwen3 4B

Purpose:

* Repair Report Generation

---

# RAG Layer

## Embedding Model

BAAI/bge-small-en-v1.5

Purpose:

* Text Embeddings

## Vector Database

FAISS

Purpose:

* Similarity Search
* Manual Retrieval

---

# Storage Layer

## Database

SQLite

Purpose:

* Sessions
* Reports
* Metadata

## File Storage

Local Filesystem

Folders:

* manuals/
* uploads/
* reports/

---

# Model Runtime

## Ollama

Purpose:

* Local Model Hosting
* Local Inference
* Offline Processing

---

# Development Tools

VS Code

Git

Docker

Postman

Linux

---

# Architecture Summary

Frontend:
Next.js

Backend:
FastAPI

AI Runtime:
Ollama

Vision:
MiniCPM-V 2.6

Reasoning:
Qwen3 4B

Embeddings:
BGE Small

Vector Store:
FAISS

Database:
SQLite

Operating System:
Linux
