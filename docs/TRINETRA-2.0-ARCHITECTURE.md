# TRINETRA 2.0 Architecture

## Product direction

TRINETRA 2.0 is a cloud-hosted control centre for a user's own Windows computer.
The browser dashboard and Telegram bot are clients of one cloud API. A Windows
agent initiates an outbound HTTPS connection to the API; the laptop does not
listen on a public inbound port.

## Components

- Web: React + TypeScript + Vite.
- API: FastAPI for authentication, authorization, command validation and transfers.
- Identity/data: Supabase Auth + PostgreSQL with Row Level Security.
- Storage: Private Supabase Storage bucket.
- Windows agent: Python process that connects outbound.
- Telegram: Existing bot is migrated to the shared command service.

## Trust boundaries

1. Browser users authenticate with Supabase Auth. The API must verify access
   tokens and enforce ownership for every device, command and transfer.
2. The current agent bootstrap uses one shared bearer token for local development
   only. Before public deployment, replace it with per-device random credentials,
   store only credential hashes, support rotation/revocation and rate-limit attempts.
3. Agent commands are an enum allowlist. Never accept arbitrary shell commands.
4. File operations remain inside PC_ROOT and preserve existing path protections.
5. Screen recording is manual and visible, with a local stop control.
6. Power actions require explicit confirmation and a visible cancellable countdown.
7. Cloud storage is private. Never expose secret keys in browser code.

## Initial command vocabulary

- system.status
- system.screenshot
- files.list, files.upload, files.download
- process.list
- recording.start, recording.stop
- power.schedule_shutdown, power.schedule_hibernate, power.cancel

The vocabulary is a protocol contract, not a claim that every operation exists.
The initial agent milestone only sends heartbeats; the API returns no commands.

## Local development

### API

    cd backend
    py -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    Copy-Item .env.example .env
    # Set TRINETRA_AGENT_TOKEN to a long random value in backend/.env
    uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

### Agent (another terminal)

    cd agent
    py -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    Copy-Item .env.example .env
    # Set TRINETRA_API_URL and the same TRINETRA_AGENT_TOKEN
    py main.py

The initial local connection uses HTTP on loopback only. For cloud deployment,
use HTTPS and per-device credentials. Do not expose the development API or
shared bootstrap token to the public internet.

### Web preview

    cd web
    npm install
    npm run dev

The current web page is a static foundation preview. Login, cloud API calls and
device controls are not yet wired.

## Database setup

1. Create a Supabase project only after selecting the organization and checking
   current pricing and region.
2. Install and initialize the Supabase CLI.
3. Run: supabase migration new trinetra_foundation
4. Review database/schema.sql and copy its approved SQL into the generated
   migration file.
5. Create a private Storage bucket named trinetra-private using the Storage API
   or Dashboard. Do not modify Storage metadata tables directly.
6. Review and apply database/storage-policies.sql.
7. Add pgTAP tests for allow/deny cases before enabling the project for users.

The schema files are drafts and have not been applied to a Supabase project.
RLS must be tested against real authenticated and anonymous sessions.

## Deployment sequence

1. Deploy API with TLS and restricted CORS origins.
2. Configure Supabase URL and publishable key in the frontend; keep secret keys
   only in server-side environment variables.
3. Configure the Telegram bot webhook/worker on the backend.
4. Register each Windows agent with a one-time pairing flow and per-device key.
5. Add command queue persistence, idempotency, expiry and audit events.
6. Enable file transfer after private Storage policies are tested.
7. Add monitoring and recording modules with explicit user-visible controls.

## Current implementation status

- API health endpoint: implemented.
- Agent bearer-token heartbeat: implemented for local prototype.
- In-memory device presence: prototype only.
- Agent command queue: not implemented; endpoint returns no command.
- Supabase schema: draft only; not applied or tested on a live project.
- Storage policies: draft only; require a private bucket and policy tests.
- Web dashboard: static preview; no authentication or live API wiring.
- Telegram integration: existing bot remains unchanged in this milestone.
