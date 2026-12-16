# Garage Lambert & Fils

Responsive Angular landing page, booking flow, authenticated workshop interface (`/atelier`), account settings (`/compte`), and FastAPI/SQLite backend.

The sample service catalogue and prices are fictional. Pending reservations temporarily consume workshop capacity. Accounts are created by an administrator; there is no public registration. This is a local exercise, not a production deployment.

## Run locally

On the first launch, set credentials for the initial administrator in PowerShell, then start the API. The account is created only when the database has no users:

```powershell
$env:GARAGE_ADMIN_EMAIL = Read-Host "Adresse e-mail du premier administrateur"
$securePassword = Read-Host "Mot de passe initial (12 caractères minimum)" -AsSecureString
$env:GARAGE_ADMIN_PASSWORD = [System.Net.NetworkCredential]::new("", $securePassword).Password
uv run garagelambert
```

Keep the credentials private; do not commit them. After the first admin is created, administrators can create and manage accounts at `/admin/utilisateurs`. Users can update only their own profile at `/compte`; the workshop planning and user management require the admin role. Sessions expire after eight hours.

The API listens on `http://127.0.0.1:8000`; interactive API documentation is at `http://127.0.0.1:8000/docs`.

Start Angular in a second terminal:

```bash
npm install
npm start
```

Open the local URL printed by Angular CLI (usually `http://localhost:4200/`).
SQLite creates its database at `data/garage-lambert.sqlite3`.

## Verify

```bash
npm run build
npm test -- --watch=false
uv run pytest
```
