# Database Architecture

## Overview

The system uses a hybrid storage architecture.

```text
System
 │
 ├── SQLite Database
 │
 ├── FAISS Vector Database
 │
 └── Local File Storage
```

---

# 1. SQLite Database

Purpose:

Store application data.

Tables:

### Sessions

Stores:

* Session ID
* Query
* Status
* Timestamp

### Reports

Stores:

* Generated Reports
* Confidence Scores
* Equipment Type

### Documents

Stores:

* Manual Metadata
* Upload Dates
* File Names

---

# 2. FAISS Vector Database

Purpose:

Store document embeddings.

Stores:

* Manual Chunks
* Embedding Vectors
* Source References

Example:

```text
Bearing Failure
→ Vector Embedding
→ Stored in FAISS
```

---

# 3. Local File Storage

Folder Structure

```text
manuals/
uploads/
reports/
```

### manuals/

Stores:

* PDF Manuals
* DOCX Files
* SOP Documents

### uploads/

Stores:

* User Uploaded Images

### reports/

Stores:

* Generated Reports
* Exported PDFs

---

# Database Flow

```text
PDF Manual
     │
     ▼
Document Loader
     │
     ▼
Chunking
     │
     ▼
Embeddings
     │
     ▼
FAISS

User Image
     │
     ▼
FastAPI
     │
     ▼
SQLite Session
     │
     ▼
Report Storage
```

---

# Why SQLite?

Advantages:

* Lightweight
* No server required
* Easy deployment
* Perfect for MVP

Future Upgrade:

```text
SQLite
   ↓
PostgreSQL
```
