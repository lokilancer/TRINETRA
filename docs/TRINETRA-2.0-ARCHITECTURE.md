# TRINETRA 2.0 Architecture

## Authentication and pairing
- The web client signs in with Supabase Auth using the publishable key only.
- FastAPI validates each user access token against the Supabase Auth user endpoint.
- Pairing codes are high-entropy, short-lived (five minutes), stored as SHA-256 hashes, and consumed by a transaction that locks the pairing row.
- Each paired Windows agent receives a unique random credential once. Only its SHA-256 hash is stored in public.devices.
- The agent stores the plaintext credential in Windows Credential Manager through Python keyring.
- Supabase service-role credentials are server-only and must never appear in browser variables or source control.

## Local setup
### Supabase
1. Create a dedicated project after checking its region and current pricing.
2. Apply the reviewed foundation schema, then database/auth-pairing.sql.
3. Keep SUPABASE_SERVICE_ROLE_KEY only in the backend environment.
4. Enable email confirmation and set the allowed redirect URLs in Supabase Auth.

### API
    cd backend
    py -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    Copy-Item .env.example .env
    # Fill SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY and SUPABASE_SERVICE_ROLE_KEY
    uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

### Web
    cd web
    npm install
    Copy-Item .env.example .env
    # Fill VITE_SUPABASE_URL, VITE_SUPABASE_PUBLISHABLE_KEY, VITE_TRINETRA_API_URL
    npm run dev

### Windows agent
    cd agent
    py -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    Copy-Item .env.example .env
    # Set TRINETRA_API_URL; pair from the signed-in dashboard:
    py pair.py
    # Put the returned device ID in agent/.env, then:
    py main.py

Cloud deployment requires HTTPS. HTTP is accepted only for local loopback development. The API does not execute remote commands in this milestone.

## Limitations
- No Supabase project is connected yet; SQL has not been applied or tested against a live database.
- Device revocation UI/API is a required pre-launch follow-up.
- Agent polls an empty command endpoint and does not execute commands.
- File transfer, Telegram account linking and monitoring controls are not implemented.
