# TRINETRA 2.0 — Cloud Foundation Preview

This branch adds the first cloud architecture scaffold alongside the existing
Telegram bot. The original bot and modules are intentionally unchanged.

## Included

- FastAPI API with health endpoint and protected agent heartbeat.
- Python Windows agent with an outbound-only heartbeat loop.
- React + TypeScript dashboard preview with a charcoal/lime theme.
- Supabase schema and private Storage policy drafts.
- Architecture and implementation-status documentation.

## Not enabled yet

The dashboard is not authenticated and does not control a laptop yet. The
agent only reports presence; it cannot receive or execute commands. The SQL
files have not been applied to a Supabase project. Do not deploy this preview
as a public remote-control service.

See docs/TRINETRA-2.0-ARCHITECTURE.md for setup and next steps.
