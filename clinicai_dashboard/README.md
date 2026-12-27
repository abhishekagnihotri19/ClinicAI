# ClinicAI Admin Dashboard (read-only MVP)

A Streamlit dashboard for the existing ClinicAI PostgreSQL database.

## Included pages

- Overview: today's confirmed appointments, patient count, active conversations, future available slots, appointment status and trends.
- Appointments: date/status filters and search by patient, phone or booking reference.
- Patients: patient directory and appointment counts.
- Doctors & Slots: doctor directory and upcoming slot availability.
- Automation Monitor: conversation sessions and workflow error logs.

All database connections are configured as read-only at the PostgreSQL connection level. This MVP does not create, update, cancel, or reschedule appointments.

## 1. Create a read-only PostgreSQL user

In pgAdmin, connect to the `clinicai` database and run `dashboard_readonly_user.sql` as a role that can create roles and grant table permissions. Replace the password placeholder first. If the role already exists, do not run the CREATE ROLE statement again; use `ALTER ROLE clinicai_dashboard_ro WITH PASSWORD 'your-new-password';` and re-run the GRANT statements as appropriate.

## 2. Install on Windows

Open Command Prompt or PowerShell in this folder:

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and enter the password of `clinicai_dashboard_ro`. Keep `.env` private and do not share it or upload it to GitHub.

## 3. Start the dashboard

```powershell
streamlit run app.py
```

Streamlit will print a local URL, usually `http://localhost:8501`.

## Notes

- The dashboard uses `Asia/Kolkata` for appointment date grouping and display.
- The app assumes the schema shown in the ClinicAI pgAdmin screenshots: `appointments`, `appointment_slots`, `patients`, `doctors`, `conversation_sessions`, and `clinicai_workflow_error_logs`.
- This first version is intended for local demonstration. Add authentication, role-based access, HTTPS, audit controls and deployment hardening before exposing it outside a trusted local environment.
- The sample CSS imports Google Fonts; if the machine is offline, the interface falls back to the browser's default sans-serif font.
