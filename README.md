# Samreddhe Singh – Consultation Website

Responsive Flask consultation website with enquiry form, admin login and enquiry management.

## Project structure

- `app/` – Flask application, routes, models, templates and static assets
- `api/index.py` – Vercel serverless entry point
- `vercel.json` – Vercel routing and template/static file inclusion
- `run.py` – local development and Render entry point
- `Procfile` – Render/Gunicorn process declaration

## Run locally on Windows

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python run.py
```

Open `http://127.0.0.1:5000`. Local development uses SQLite at `instance/samreddhe.db` unless `DATABASE_URL` is set.

## Deploy to Render (Web Service)

- Root Directory: leave blank (repository root)
- Build Command: `pip install -r requirements.txt`
- Start Command: `gunicorn run:app`
- Add the environment variables listed below in Render → Environment.

`run.py` exports the Flask object as `app`, so the correct Gunicorn target is `run:app` (not `app:app`).

## Deploy to Vercel

The repository includes `api/index.py` and `vercel.json` for Vercel's Python Functions runtime. Import the project root repository and deploy it. Do not use the Render/Gunicorn start command on Vercel; Vercel invokes `api/index.py` as a serverless function.

Set these variables in Vercel → Project → Settings → Environment Variables, then redeploy:

- `SECRET_KEY` – long, random secret
- `ADMIN_USERNAME` – desired admin username
- `ADMIN_PASSWORD` – strong admin password
- `DATABASE_URL` – persistent MySQL connection URL, e.g. `mysql+pymysql://USER:PASSWORD@HOST:PORT/DB_NAME?charset=utf8mb4`

**Important database note:** Vercel's `/tmp` SQLite fallback is temporary and is not suitable for storing real enquiries. For persistent enquiries and admin data, configure a reachable MySQL database using `DATABASE_URL`. URL-encode special characters in the database username/password. If your database provider requires TLS/SSL, use the provider's documented connection parameters/certificate settings.

## Admin panel

Open `/admin/login`. For local development only, the default credentials are `admin` / `ChangeMe123!`. Always set a unique `ADMIN_USERNAME` and strong `ADMIN_PASSWORD` before public deployment. If an admin account already exists, changing the environment password does not automatically change that existing account's stored password hash.

## Database

SQLite is convenient for local development. For deployment, use a persistent MySQL database. The application creates its tables and initial service rows when it starts and the configured database is reachable.

## Before going live

- Replace portrait placeholders with approved photographs.
- Verify business details and contact information.
- Publish testimonials only with client permission.
- Add a privacy policy before collecting real customer enquiries.
- Configure database backups and restrict admin credentials.
