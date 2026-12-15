# Bilal Airlines

A first web version of the Airline Ticket Management System using Python, Streamlit, and Supabase.

## What this version does

- Public visitors can submit a booking request.
- The administrator can sign in and view all passenger records.
- The administrator can approve/reject requests, set ticket prices, edit records, and delete records.
- Dashboard metrics, destination chart, search, sorting, and CSV export are included.

**Important:** This is a booking-request management prototype. It does not connect to airline inventory, reserve real seats, process payments, or issue official flight tickets.

## 1. Create the Supabase database

1. Create a project at https://supabase.com/.
2. Open the project's SQL Editor.
3. Copy and run the contents of `schema.sql`.
4. In Project Settings / API, copy the Project URL and the `service_role` key. Treat the service-role key like a password.

## 2. Run locally

Install Python 3.10 or newer. In this project folder:

```bash
python -m venv .venv
```

Activate the environment:

Windows:
```bash
.venv\Scripts\activate
```

macOS/Linux:
```bash
source .venv/bin/activate
```

Install packages:
```bash
pip install -r requirements.txt
```

Create `.streamlit/secrets.toml` by copying `.streamlit/secrets.toml.example`, then fill in your Supabase URL, service-role key, and a strong admin password.

Run:
```bash
streamlit run app.py
```

## 3. Publish it

1. Create a private GitHub repository for the project.
2. Upload `app.py`, `requirements.txt`, `schema.sql`, `.gitignore`, and `README.md`.
3. Do NOT upload `.streamlit/secrets.toml` or your service-role key.
4. Deploy the repository using Streamlit Community Cloud.
5. In the app's deployment settings, add these secrets:

```toml
SUPABASE_URL = "https://YOUR-PROJECT.supabase.co"
SUPABASE_SERVICE_ROLE_KEY = "YOUR-SUPABASE-SERVICE-ROLE-KEY"
ADMIN_PASSWORD = "YOUR-STRONG-UNIQUE-ADMIN-PASSWORD"
```

6. Deploy and test the public booking form and admin dashboard.

## Security and production notes

- The service-role key must remain only in server-side Streamlit Secrets.
- The admin password is a simple first-release gate, not a full multi-user authentication system.
- Before real commercial use, add proper administrator authentication, rate limiting / anti-spam, privacy notice and data-retention rules, backups, monitoring, and tests.
- Do not collect sensitive identity or payment-card data in this prototype.
