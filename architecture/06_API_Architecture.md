# API Architecture

## Overview

FastAPI acts as the entry point for all system interactions.

Responsibilities:

* Receive image uploads
* Receive user queries
* Call Supervisor Agent
* Return repair reports
* Manage sessions

---

# API Flow

```text id="l0v8ga"
User
 │
 ▼
POST /diagnose
 │
 ▼
FastAPI
 │
 ▼
Supervisor Agent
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
JSON Response
```

---

# Endpoint 1

## Diagnose Equipment

```http id="7z3h4q"
POST /api/v1/diagnose
```

### Request

```json id="vq8qln"
{
  "image":"machine.jpg",
  "query":"Motor is overheating and making noise"
}
```

### Response

```json id="hy4plw"
{
  "equipment":"Electric Motor",
  "fault":"Bearing Failure",
  "confidence":0.87,
  "repair_steps":[]
}
```

---

# Endpoint 2

## Health Check

```http id="z6c26s"
GET /api/v1/health
```

Response:

```json id="63a4w6"
{
  "status":"healthy"
}
```

---

# Endpoint 3

## Upload Manuals

```http id="jmhdfn"
POST /api/v1/manuals/upload
```

Purpose:

Upload PDF manuals into the RAG system.

---

# Endpoint 4

## List Manuals

```http id="l7vsgs"
GET /api/v1/manuals
```

Purpose:

Show uploaded manuals.

---

# Response Standards

All responses should include:

* status
* timestamp
* processing_time
* data

Example:

```json id="t2j6wk"
{
  "status":"success",
  "processing_time":"25s",
  "data":{}
}
```
