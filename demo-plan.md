# Claude Code Demo - Standalone Prompts

Copy-paste these directly into a **fresh Claude Code session**.

---

## PART 1: GREENFIELD

### Prompt 1 - Scaffold Backend + Frontend

```
Build a full-stack application for extracting IC component information from PDF datasheets.

Backend - FastAPI:
Architecture: Client → FastAPI Application (Routes → Service → Repo)
- PostgreSQL for storing extraction results
- MinIO for PDF file storage
- RabbitMQ + TaskIQ Worker for async PDF processing

Project structure (clean architecture):
/app
/routes    - API endpoints (upload PDF, get extraction results, job status)
/services  - business logic (PDF extraction, AI mapping)
/repos     - database & storage access (PostgreSQL, MinIO)
/workers   - TaskIQ worker consuming from RabbitMQ
/models    - SQLAlchemy models & Pydantic schemas
/config    - settings loaded from .env

Backend API endpoints needed:
- POST /api/upload         - upload PDF file(s)
- GET  /api/jobs           - list all extraction jobs with status
- GET  /api/jobs/{id}      - get job detail + extraction results
- GET  /api/jobs/{id}/download - download the output Excel file
- GET  /api/health         - health check

Frontend - React + Vite:
/frontend
/src
/components  - reusable UI components
/pages       - main pages
/services    - API client (axios)
/types       - TypeScript interfaces

Frontend pages:
1. Upload Page - drag & drop PDF upload area, submit button, show upload progress
2. Jobs List Page - table of all extraction jobs (filename, status, created date, actions)
3. Job Detail Page - show extracted pin data as an interactive table matching the Excel template columns:
(Pin Number, Pin Name, Terminal Type, Direction, Ratings Min/Max, Supply Voltage Min/Typ/Max, Signal Voltage Min/Typ/Max, Termination Type, Connected Filter Type, Termination End Pin Name)
- Include a "Download Excel" button

UI style: clean, modern, use Tailwind CSS + shadcn/ui components.
Use React Router for navigation. Use TanStack Query for data fetching.

Infrastructure:
- docker-compose.yml for PostgreSQL, MinIO, RabbitMQ (use exact images already on my machine: postgres:16-alpine, minio/minio:latest, rabbitmq:3-management-alpine)
- On my device, Im having uv (for python) and npm, npx. Use those for local environment.
- .env file for configuration
- Alembic for database migrations
- Enable CORS on FastAPI for frontend dev server
```

---

### Prompt 2 - Implement Extraction Logic

```
Now implement the core PDF datasheet extraction service. The goal is to extract pin-level information from IC datasheets (PDF) and output structured Excel files.

Input: PDF datasheets of IC components (e.g. ./data/LM358.pdf)

Output: Excel files matching the template in ./Output-template.xlsx. The template has these columns per pin:
- Terminal Basic Info: Pin Number, Pin Name
- Terminal Function: Terminal Type (e.g. Signal(Digital), Signal(Analog), Power, Ground), Direction (Input, Output, Bidirectional, Power)
- Ratings - Input Absolute: Min, Max
- Supply Voltage: Min, Typ, Max
- Signal Voltage (Analog): Min, Typ, Max
- Application Info: Termination Type, Connected Filter Type, Termination End Pin Name

Each PDF = 1 IC component = multiple rows in Excel (one row per pin).

Implementation approach:
1. Use docling (DocumentConverter) to convert PDF to markdown
2. Filter only relevant sections from the markdown (Pin Description tables, Absolute Maximum Ratings, Electrical Characteristics, Recommended Operating Conditions) to avoid token limit issues with large PDFs
3. Send filtered sections to Azure OpenAI GPT-4.1 with structured JSON output to map datasheet data into the template schema
4. Use openpyxl to write the JSON results into Excel following the Output-template.xlsx format

Azure OpenAI config from .env (already added):
- AZURE_OPENAI_API_KEY
- AZURE_OPENAI_ENDPOINT
- AZURE_OPENAI_API_VERSION=2025-01-01-preview
- AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4.1

Wire this extraction flow into the TaskIQ worker so it runs asynchronously when a PDF is uploaded.
Also store the extracted JSON results in PostgreSQL so the frontend can display the pin data table.
```

---

### Prompt 3 - Run & Verify End-to-End

```
Start the full stack and run an end-to-end test:

1. Start docker-compose (PostgreSQL, MinIO, RabbitMQ)
2. Run Alembic migrations
3. Start the FastAPI backend
4. Start the React frontend dev server
5. Upload 1 PDF file from ./OneDrive_1_2-24-2026/LM358.pdf via the API to test
6. Wait for extraction to complete
7. Verify the results are correct and the Excel file is downloadable

Fix any issues that arise.
```

---

## PART 2: BROWNFIELD

### Prompt 4 - Migrate FastAPI → Express.js

```
Migrate the entire FastAPI Python backend in ./app/ to Node.js Express.js with TypeScript for better performance. Keep the React frontend as-is (it should work with the new backend since API contracts stay the same).

Current Python stack → Target Node.js stack:
- FastAPI routes → Express.js routes
- Pydantic schemas → Zod validation
- SQLAlchemy + Alembic → Sequelize ORM + migrations
- MinIO Python SDK → minio-js
- aio-pika / RabbitMQ → amqplib
- TaskIQ workers → BullMQ workers
- docling (PDF extraction) → call via Python subprocess (keep as-is since no Node.js equivalent)
- openpyxl → exceljs
- httpx / openai SDK → openai Node.js SDK for Azure OpenAI

Requirements:
- Keep the same clean architecture: routes → services → repos
- Keep the same API contracts (same endpoints, same request/response format) so the React frontend works without changes
- Keep the same docker-compose.yml (only change the app service)
- Use TypeScript with strict mode
- Use pnpm for package management
- Put the migrated code in ./express-app/ folder
```

---

### Prompt 5 - Verify Migration & Compare

```
1. Start the Express.js backend from ./express-app/ and verify it works with the existing React frontend:
   - Upload LM358.pdf
   - Check the extraction results display correctly in the UI
   - Download the Excel file

2. Show me a side-by-side comparison of the FastAPI (./app/) vs Express.js (./express-app/) implementation:
   - Route definitions
   - Service layer
   - Repository layer
   - Worker (TaskIQ vs BullMQ)
   - Summary of all technology substitutions made

Format as a markdown table where possible.
```

---

## Quick Reference Card

| Step | Time | Prompt # | What Happens | Wow Factor |
|------|------|----------|--------------|------------|
| Scaffold | 0-3 min | **Prompt 1** | Full-stack: FastAPI + React + Docker | 20+ files, backend + frontend in one shot |
| Core logic | 3-7 min | **Prompt 2** | Docling + Azure OpenAI + Excel pipeline | Domain understanding + multi-tool integration |
| Run & show UI | 7-10 min | **Prompt 3** | Live demo: upload LM358.pdf → see results in browser | It actually works end-to-end with a real UI |
| Migrate | 10-15 min | **Prompt 4** | Python → TypeScript full backend migration | Same React frontend, new backend |
| Verify & compare | 15-18 min | **Prompt 5** | Same UI works + architecture comparison | Seamless migration proof |

## Demo Flow

```
┌─────────────────────────────────────────────────────────┐
│  GREENFIELD (Prompts 1-3)                               │
│                                                         │
│  Prompt 1: Scaffold full-stack app                      │
│     → FastAPI backend + React frontend + Docker         │
│                                                         │
│  Prompt 2: Implement PDF extraction logic               │
│     → Docling + Azure OpenAI + Excel generation         │
│                                                         │
│  Prompt 3: Run & show in browser                        │
│     → Upload LM358.pdf → See pin data table → Download  │
├─────────────────────────────────────────────────────────┤
│  BROWNFIELD (Prompts 4-5)                               │
│                                                         │
│  Prompt 4: Migrate backend FastAPI → Express.js         │
│     → Same API contracts, React frontend unchanged      │
│                                                         │
│  Prompt 5: Verify + side-by-side comparison             │
│     → Same UI works with new backend                    │
└─────────────────────────────────────────────────────────┘
```
