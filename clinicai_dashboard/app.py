from __future__ import annotations

import os
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import URL, create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env", override=True)
IST = ZoneInfo("Asia/Kolkata")
TODAY_IST = datetime.now(IST).date()

st.set_page_config(
    page_title="ClinicAI | Admin Dashboard",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -----------------------------
# Theme and layout
# -----------------------------

st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');

      /* Explicit light palette: avoid mixed dark/light theme contrast. */
      :root {
        color-scheme: light;
        --clinic-text: #1f2937;
        --clinic-muted: #64748b;
        --clinic-heading: #14243a;
        --clinic-page: #f5f7fb;
        --clinic-card: #ffffff;
      }

      html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
      .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
        background: var(--clinic-page) !important;
        color: var(--clinic-text) !important;
      }
      .stApp p, .stApp li, .stApp label, .stApp [data-testid="stCaptionContainer"],
      .stApp [data-testid="stMarkdownContainer"] {
        color: var(--clinic-text);
      }
      .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6,
      .stApp [data-testid="stMarkdownContainer"] h1,
      .stApp [data-testid="stMarkdownContainer"] h2,
      .stApp [data-testid="stMarkdownContainer"] h3,
      .stApp [data-testid="stMarkdownContainer"] h4,
      .stApp [data-testid="stMarkdownContainer"] h5,
      .stApp [data-testid="stMarkdownContainer"] h6 {
        color: var(--clinic-heading) !important;
        opacity: 1 !important;
      }
      .stApp [data-testid="stCaptionContainer"], .muted, .brand-sub {
        color: var(--clinic-muted) !important;
        opacity: 1 !important;
      }

      [data-testid="stSidebar"] { background: #101b2d !important; }
      [data-testid="stSidebar"] * { color: #e8eef8 !important; }
      [data-testid="stSidebar"] [data-testid="stRadio"] label {
        padding: 8px 10px; border-radius: 8px;
      }

      .brand-title {
        font-family: 'Manrope', sans-serif; font-size: 29px; font-weight: 800;
        color: #14243a !important; letter-spacing: -1px;
      }
      .brand-sub {
        color: #64748b !important; font-size: 12px; margin-top: -5px;
        letter-spacing: 1.4px;
      }
      .section-title {
        font-family: 'Manrope', sans-serif; color: #16263d !important;
        font-size: 22px; font-weight: 800; opacity: 1 !important;
      }
      .muted { color: #64748b !important; font-size: 13px; }

      div[data-testid="stMetric"] {
        background: #ffffff !important; border: 1px solid #e7ecf3;
        padding: 17px 18px; border-radius: 15px;
        box-shadow: 0 3px 12px rgba(20,40,70,.035);
      }
      div[data-testid="stMetricLabel"],
      div[data-testid="stMetricLabel"] p,
      div[data-testid="stMetricLabel"] label,
      div[data-testid="stMetricLabel"] span {
        color: #526176 !important; opacity: 1 !important;
        font-weight: 600 !important;
      }
      div[data-testid="stMetricValue"],
      div[data-testid="stMetricValue"] div {
        color: #172a43 !important; opacity: 1 !important;
        font-family: 'Manrope', sans-serif;
      }
      div[data-testid="stVerticalBlockBorderWrapper"] { border-radius: 15px; }
      .status-pill { border-radius: 99px; padding: 4px 9px; font-size: 12px; font-weight: 700; }
      .topline { border-bottom: 1px solid #e7ecf3; padding-bottom: 14px; margin-bottom: 22px; }
      .small-note {
        background: #eef5ff; border: 1px solid #dbe9ff; padding: 11px 14px;
        border-radius: 10px; color: #355276 !important; font-size: 13px;
      }

      
/* -----------------------------------------
   INPUT FIELDS — CONSISTENT LIGHT THEME
------------------------------------------ */

/* Text input and search fields */
.stApp [data-testid="stTextInput"] input,
.stApp [data-testid="stNumberInput"] input,
.stApp [data-baseweb="input"] input,
.stApp [data-testid="stTextArea"] textarea,
.stApp [data-baseweb="textarea"] textarea {

    background-color: #ffffff !important;
    color: #1f2937 !important;
    -webkit-text-fill-color: #1f2937 !important;
    caret-color: #2563eb !important;
    opacity: 1 !important;
}

/* Input field containers */
.stApp [data-baseweb="input"],
.stApp [data-baseweb="textarea"] {

    background-color: #ffffff !important;
    border: 1px solid #cbd5e1 !important;
    border-radius: 8px !important;
}

/* Placeholder text */
.stApp input::placeholder,
.stApp textarea::placeholder {

    color: #94a3b8 !important;
    -webkit-text-fill-color: #94a3b8 !important;
    opacity: 1 !important;
}

/* Blue border when user clicks an input */
.stApp [data-baseweb="input"]:focus-within,
.stApp [data-baseweb="textarea"]:focus-within {

    border-color: #2563eb !important;
    box-shadow: 0 0 0 1px #2563eb !important;
}

/* Dropdown controls */
.stApp [data-baseweb="select"] * {
    color: #1f2937 !important;
}

/* Data tables */
.stApp [data-testid="stDataFrame"] {
    background: #ffffff !important;
}

.stApp [data-testid="stDataFrame"] * {
    color: #1f2937 !important;
}

/* Charts */
div[data-testid="stPlotlyChart"] {
    background: transparent !important;
}

      div[data-testid="stPlotlyChart"] { background: transparent !important; }
      footer { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)


# -----------------------------
# Database: read-only connection
# -----------------------------

@st.cache_resource(show_spinner=False)
def get_engine() -> Engine:
    host = os.getenv("PGHOST", "localhost")
    port = int(os.getenv("PGPORT", "5432"))
    database = os.getenv("PGDATABASE", "clinicai")
    username = os.getenv("PGUSER", "clinicai_dashboard_ro")
    password = os.getenv("PGPASSWORD", "")

    if not password:
        raise RuntimeError(
            "Database password is not configured. Copy .env.example to .env "
            "and enter the read-only PostgreSQL user's password."
        )

    url = URL.create(
        drivername="postgresql+psycopg2",
        username=username,
        password=password,
        host=host,
        port=port,
        database=database,
    )
    # Every transaction opened by this dashboard is read-only.
    return create_engine(
        url,
        pool_pre_ping=True,
        pool_recycle=1800,
        connect_args={
            "options": "-c default_transaction_read_only=on -c timezone=Asia/Kolkata"
        },
    )


def read_df(engine: Engine, sql: str, params: dict | None = None) -> pd.DataFrame:
    with engine.connect() as connection:
        return pd.read_sql(text(sql), connection, params=params or {})


def clinic_id() -> int:
    try:
        return int(os.getenv("CLINIC_ID", "1"))
    except ValueError:
        return 1


CLINIC_ID = clinic_id()


# -----------------------------
# SQL queries, based on the schema shared by the user
# -----------------------------

SUMMARY_SQL = """
SELECT
    (SELECT COUNT(*)
       FROM appointments a
       JOIN appointment_slots s ON s.id = a.slot_id AND s.clinic_id = a.clinic_id
      WHERE a.clinic_id = :clinic_id
        AND a.status = 'confirmed'
        AND (s.slot_start AT TIME ZONE 'Asia/Kolkata')::date = :today
    ) AS today_appointments,
    (SELECT COUNT(*) FROM patients p WHERE p.clinic_id = :clinic_id) AS total_patients,
    (SELECT COUNT(*)
       FROM conversation_sessions cs
      WHERE cs.clinic_id = :clinic_id
        AND cs.expires_at > NOW()
        AND COALESCE(cs.state, '') NOT IN ('idle', 'completed')
    ) AS active_conversations,
    (SELECT COUNT(*)
       FROM appointment_slots s
      WHERE s.clinic_id = :clinic_id
        AND s.status = 'available'
        AND s.slot_start > NOW()
    ) AS future_available_slots,
    (SELECT COUNT(*) FROM appointments a WHERE a.clinic_id = :clinic_id AND a.status = 'confirmed') AS confirmed_appointments,
    (SELECT COUNT(*) FROM appointments a WHERE a.clinic_id = :clinic_id AND a.status = 'cancelled') AS cancelled_appointments
"""

APPOINTMENTS_SQL = """
SELECT
    a.id AS appointment_id,
    a.booking_reference,
    COALESCE(NULLIF(BTRIM(a.patient_name_snapshot), ''), p.patient_name) AS patient_name,
    p.phone,
    d.doctor_name,
    a.status,
    s.slot_start AT TIME ZONE 'Asia/Kolkata' AS appointment_start_ist,
    s.slot_end AT TIME ZONE 'Asia/Kolkata' AS appointment_end_ist,
    a.created_at
FROM appointments a
LEFT JOIN patients p ON p.id = a.patient_id AND p.clinic_id = a.clinic_id
LEFT JOIN doctors d ON d.id = a.doctor_id AND d.clinic_id = a.clinic_id
LEFT JOIN appointment_slots s ON s.id = a.slot_id AND s.clinic_id = a.clinic_id
WHERE a.clinic_id = :clinic_id
  AND (s.slot_start AT TIME ZONE 'Asia/Kolkata')::date BETWEEN :start_date AND :end_date
  AND (:status = 'All' OR a.status = :status)
  AND (
      :search = ''
      OR LOWER(COALESCE(a.booking_reference, '') || ' ' ||
               COALESCE(a.patient_name_snapshot, '') || ' ' ||
               COALESCE(p.patient_name, '') || ' ' ||
               COALESCE(p.phone, '') || ' ' ||
               COALESCE(d.doctor_name, '')) LIKE '%' || LOWER(:search) || '%'
  )
ORDER BY s.slot_start DESC NULLS LAST
LIMIT 500
"""

PATIENTS_SQL = """
SELECT
    p.id AS patient_id,
    p.patient_name,
    p.phone,
    p.created_at,
    COUNT(a.id) AS total_appointments,
    COUNT(a.id) FILTER (WHERE a.status = 'confirmed') AS confirmed_appointments,
    COUNT(a.id) FILTER (WHERE a.status = 'cancelled') AS cancelled_appointments,
    MAX(s.slot_start AT TIME ZONE 'Asia/Kolkata') AS last_appointment_ist
FROM patients p
LEFT JOIN appointments a ON a.patient_id = p.id AND a.clinic_id = p.clinic_id
LEFT JOIN appointment_slots s ON s.id = a.slot_id AND s.clinic_id = a.clinic_id
WHERE p.clinic_id = :clinic_id
  AND (:search = '' OR LOWER(p.patient_name || ' ' || p.phone) LIKE '%' || LOWER(:search) || '%')
GROUP BY p.id, p.patient_name, p.phone, p.created_at
ORDER BY p.created_at DESC NULLS LAST
LIMIT 500
"""

DOCTORS_SQL = """
SELECT
    d.id AS doctor_id,
    d.doctor_name,
    d.speciality,
    d.consultation_fee,
    d.is_active,
    COUNT(a.id) FILTER (WHERE a.status = 'confirmed') AS confirmed_appointments
FROM doctors d
LEFT JOIN appointments a ON a.doctor_id = d.id AND a.clinic_id = d.clinic_id
WHERE d.clinic_id = :clinic_id
GROUP BY d.id, d.doctor_name, d.speciality, d.consultation_fee, d.is_active
ORDER BY d.is_active DESC, d.doctor_name
"""

SLOTS_BY_DAY_SQL = """
SELECT
    (s.slot_start AT TIME ZONE 'Asia/Kolkata')::date AS slot_date,
    COUNT(*) FILTER (WHERE s.status = 'available') AS available_slots,
    COUNT(*) FILTER (WHERE s.status = 'booked') AS booked_slots
FROM appointment_slots s
WHERE s.clinic_id = :clinic_id
  AND s.slot_start >= NOW()
  AND s.slot_start < NOW() + INTERVAL '15 days'
GROUP BY (s.slot_start AT TIME ZONE 'Asia/Kolkata')::date
ORDER BY slot_date
"""

WEEKLY_TREND_SQL = """
SELECT
    (s.slot_start AT TIME ZONE 'Asia/Kolkata')::date AS appointment_date,
    COUNT(*) FILTER (WHERE a.status = 'confirmed') AS confirmed,
    COUNT(*) FILTER (WHERE a.status = 'cancelled') AS cancelled
FROM appointments a
JOIN appointment_slots s ON s.id = a.slot_id AND s.clinic_id = a.clinic_id
WHERE a.clinic_id = :clinic_id
  AND s.slot_start >= NOW() - INTERVAL '29 days'
  AND s.slot_start < NOW() + INTERVAL '1 day'
GROUP BY (s.slot_start AT TIME ZONE 'Asia/Kolkata')::date
ORDER BY appointment_date
"""

SESSIONS_SQL = """
SELECT
    phone,
    state,
    context->>'management_action' AS management_action,
    updated_at,
    expires_at,
    CASE WHEN expires_at > NOW() THEN 'Active' ELSE 'Expired' END AS session_status
FROM conversation_sessions
WHERE clinic_id = :clinic_id
ORDER BY updated_at DESC NULLS LAST
LIMIT 200
"""

ERRORS_SQL = """
SELECT
    workflow_name,
    failed_node,
    error_name,
    LEFT(COALESCE(error_message, error_description, ''), 450) AS error_message,
    error_status,
    recorded_at
FROM clinicai_workflow_error_logs
ORDER BY recorded_at DESC
LIMIT 100
"""


# -----------------------------
# Sidebar
# -----------------------------

with st.sidebar:
    st.markdown("<div style='font-size:34px'>✚</div>", unsafe_allow_html=True)
    st.markdown("<div style='font-family:Manrope;font-size:23px;font-weight:800'>ClinicAI</div>", unsafe_allow_html=True)
    st.markdown("<div style='font-size:10px;letter-spacing:1.5px;color:#aab8cc'>CLINIC MANAGEMENT</div>", unsafe_allow_html=True)
    st.divider()
    page = st.radio(
        "NAVIGATION",
        ["Overview", "Appointments", "Patients", "Doctors & Slots", "Automation Monitor"],
        label_visibility="visible",
    )
    st.divider()
    st.caption(f"Clinic ID: {CLINIC_ID}")
    st.caption("Database: PostgreSQL · Read-only")
    st.caption("Timezone: Asia/Kolkata")


# -----------------------------
# Header and database check
# -----------------------------

header_left, header_right = st.columns([3, 1])
with header_left:
    st.markdown('<div class="brand-title">ClinicAI</div>', unsafe_allow_html=True)
    st.markdown('<div class="brand-sub">SMART CLINIC MANAGEMENT SYSTEM</div>', unsafe_allow_html=True)
with header_right:
    st.markdown(f"<div style='text-align:right;color:#718096;padding-top:12px;font-size:13px'>📅 {TODAY_IST.strftime('%A, %d %B %Y')} · IST</div>", unsafe_allow_html=True)
st.markdown("<div class='topline'></div>", unsafe_allow_html=True)

try:
    engine = get_engine()
    # Verify connectivity with a read-only request.
    health = read_df(engine, "SELECT current_database() AS database_name, CURRENT_TIMESTAMP AS server_time")
    st.sidebar.success("Database connected")
except (RuntimeError, SQLAlchemyError, Exception) as exc:
    st.error("Dashboard database connection is not ready.")
    st.markdown(
        "1. Install the packages from `requirements.txt`.\n"
        "2. Copy `.env.example` to `.env`.\n"
        "3. Enter the PostgreSQL read-only user's connection details.\n"
        "4. Restart Streamlit."
    )
    with st.expander("Connection details"):
        st.code(str(exc))
    st.stop()


# -----------------------------
# Data helpers
# -----------------------------

@st.cache_data(ttl=30, show_spinner=False)
def load_summary(_engine: Engine, cid: int, today: date) -> pd.DataFrame:
    return read_df(_engine, SUMMARY_SQL, {"clinic_id": cid, "today": today})

@st.cache_data(ttl=30, show_spinner=False)
def load_table(_engine: Engine, sql: str, params: dict) -> pd.DataFrame:
    return read_df(_engine, sql, params)

summary = load_summary(engine, CLINIC_ID, TODAY_IST)
metrics = summary.iloc[0].to_dict()


# -----------------------------
# Overview
# -----------------------------

if page == "Overview":
    st.markdown('<div class="section-title">Dashboard Overview</div>', unsafe_allow_html=True)
    st.markdown('<div class="muted">A live operational view of appointments, patients, availability and WhatsApp automation.</div>', unsafe_allow_html=True)
    st.write("")

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Today's appointments", f"{int(metrics['today_appointments']):,}", help="Confirmed appointments scheduled for today in India Standard Time.")
    k2.metric("Total patients", f"{int(metrics['total_patients']):,}")
    k3.metric("Active conversations", f"{int(metrics['active_conversations']):,}", help="Unexpired conversation sessions not in idle or completed state.")
    k4.metric("Future available slots", f"{int(metrics['future_available_slots']):,}")

    st.write("")
    left, right = st.columns([1.55, 1])
    with left:
        st.markdown("#### Appointment activity · Last 30 days")
        trend = load_table(engine, WEEKLY_TREND_SQL, {"clinic_id": CLINIC_ID})
        if not trend.empty:
            trend_long = trend.melt(id_vars="appointment_date", value_vars=["confirmed", "cancelled"], var_name="status", value_name="appointments")
            fig = px.bar(
                trend_long,
                x="appointment_date",
                y="appointments",
                color="status",
                barmode="group",
                color_discrete_map={"confirmed": "#2563eb", "cancelled": "#f59e0b"},
                template="plotly_white",
            )
            fig.update_layout(
                height=310, margin=dict(l=10, r=10, t=10, b=10),
                legend_title_text="Status", xaxis_title="Date", yaxis_title="Appointments",
                paper_bgcolor="#f5f7fb", plot_bgcolor="#ffffff",
                font=dict(color="#24364b"),
                xaxis=dict(color="#526176", gridcolor="#edf1f6", linecolor="#dbe3ed"),
                yaxis=dict(color="#526176", gridcolor="#edf1f6", linecolor="#dbe3ed"),
            )
            st.plotly_chart(fig, use_container_width=True, theme=None)
        else:
            st.info("No appointment activity in the selected reporting period.")

    with right:
        st.markdown("#### Appointment status")
        status_df = pd.DataFrame({
            "Status": ["Confirmed", "Cancelled"],
            "Appointments": [int(metrics["confirmed_appointments"]), int(metrics["cancelled_appointments"])],
        })
        if status_df["Appointments"].sum() > 0:
            fig = px.pie(status_df, names="Status", values="Appointments", hole=0.67,
                         color="Status", color_discrete_map={"Confirmed": "#2563eb", "Cancelled": "#f59e0b"},
                         template="plotly_white")
            fig.update_layout(
                height=310, margin=dict(l=5, r=5, t=10, b=5), legend_title_text="",
                paper_bgcolor="#f5f7fb", plot_bgcolor="#ffffff",
                font=dict(color="#24364b"),
            )
            st.plotly_chart(fig, use_container_width=True, theme=None)
        else:
            st.info("No appointment records are available yet.")

    st.markdown("#### Upcoming slot availability · 15 days")
    slots = load_table(engine, SLOTS_BY_DAY_SQL, {"clinic_id": CLINIC_ID})
    if not slots.empty:
        fig = px.bar(slots, x="slot_date", y=["available_slots", "booked_slots"], barmode="group",
                     color_discrete_map={"available_slots": "#10b981", "booked_slots": "#64748b"}, template="plotly_white")
        fig.update_layout(
            height=300, margin=dict(l=10, r=10, t=10, b=10),
            xaxis_title="Date", yaxis_title="Slots", legend_title_text="",
            paper_bgcolor="#f5f7fb", plot_bgcolor="#ffffff",
            font=dict(color="#24364b"),
            xaxis=dict(color="#526176", gridcolor="#edf1f6", linecolor="#dbe3ed"),
            yaxis=dict(color="#526176", gridcolor="#edf1f6", linecolor="#dbe3ed"),
        )
        st.plotly_chart(fig, use_container_width=True, theme=None)
    else:
        st.info("No future appointment slots found.")

    st.caption("Dashboard data is read directly from PostgreSQL. Metrics refresh automatically every 30 seconds when queried.")


# -----------------------------
# Appointments
# -----------------------------

elif page == "Appointments":
    st.markdown('<div class="section-title">Appointments</div>', unsafe_allow_html=True)
    st.markdown('<div class="muted">Search and review appointment records. This first release is read-only.</div>', unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 1, 1.5])
    start_date = col1.date_input("From date", value=TODAY_IST - timedelta(days=30))
    end_date = col2.date_input("To date", value=TODAY_IST + timedelta(days=30))
    status_filter = col3.selectbox("Appointment status", ["All", "confirmed", "cancelled"])
    search = st.text_input("Search patient, phone or booking reference", placeholder="e.g. CL-XXXXXXXXXX")
    if start_date > end_date:
        st.warning("The start date must be before the end date.")
    else:
        appts = load_table(engine, APPOINTMENTS_SQL, {
            "clinic_id": CLINIC_ID,
            "start_date": start_date,
            "end_date": end_date,
            "status": status_filter,
            "search": search.strip(),
        })
        st.caption(f"{len(appts)} record(s) shown · maximum 500")
        if not appts.empty:
            st.dataframe(appts, use_container_width=True, hide_index=True,
                         column_config={
                             "appointment_id": st.column_config.NumberColumn("ID"),
                             "booking_reference": st.column_config.TextColumn("Booking reference"),
                             "appointment_start_ist": st.column_config.DatetimeColumn("Appointment (IST)", format="DD MMM YYYY, hh:mm A"),
                             "appointment_end_ist": st.column_config.DatetimeColumn("End (IST)", format="hh:mm A"),
                         })
        else:
            st.info("No appointments match these filters.")


# -----------------------------
# Patients
# -----------------------------

elif page == "Patients":
    st.markdown('<div class="section-title">Patient Directory</div>', unsafe_allow_html=True)
    st.markdown('<div class="muted">Patient records and appointment history.</div>', unsafe_allow_html=True)
    search = st.text_input("Search patient name or phone", placeholder="Enter a name or phone number")
    patients = load_table(engine, PATIENTS_SQL, {"clinic_id": CLINIC_ID, "search": search.strip()})
    st.caption(f"{len(patients)} patient record(s) shown · maximum 500")
    if not patients.empty:
        st.dataframe(patients, use_container_width=True, hide_index=True,
                     column_config={
                         "patient_id": st.column_config.NumberColumn("Patient ID"),
                         "last_appointment_ist": st.column_config.DatetimeColumn("Last appointment (IST)", format="DD MMM YYYY, hh:mm A"),
                     })
    else:
        st.info("No patient records found.")


# -----------------------------
# Doctors and slots
# -----------------------------

elif page == "Doctors & Slots":
    st.markdown('<div class="section-title">Doctors & Schedule</div>', unsafe_allow_html=True)
    st.markdown('<div class="muted">Doctor directory and upcoming slot availability.</div>', unsafe_allow_html=True)
    doctors = load_table(engine, DOCTORS_SQL, {"clinic_id": CLINIC_ID})
    st.markdown("#### Doctors")
    if not doctors.empty:
        st.dataframe(doctors, use_container_width=True, hide_index=True,
                     column_config={"consultation_fee": st.column_config.NumberColumn("Consultation fee", format="₹ %.2f")})
    else:
        st.info("No doctors found for this clinic.")
    st.markdown("#### Slot availability · Next 15 days")
    slots = load_table(engine, SLOTS_BY_DAY_SQL, {"clinic_id": CLINIC_ID})
    if not slots.empty:
        st.dataframe(slots, use_container_width=True, hide_index=True)
        fig = px.bar(slots, x="slot_date", y=["available_slots", "booked_slots"], barmode="group",
                     color_discrete_map={"available_slots": "#10b981", "booked_slots": "#64748b"}, template="plotly_white")
        fig.update_layout(
            height=300, margin=dict(l=10, r=10, t=10, b=10),
            xaxis_title="Date", yaxis_title="Slots", legend_title_text="",
            paper_bgcolor="#f5f7fb", plot_bgcolor="#ffffff",
            font=dict(color="#24364b"),
            xaxis=dict(color="#526176", gridcolor="#edf1f6", linecolor="#dbe3ed"),
            yaxis=dict(color="#526176", gridcolor="#edf1f6", linecolor="#dbe3ed"),
        )
        st.plotly_chart(fig, use_container_width=True, theme=None)
    else:
        st.info("No future slots found.")


# -----------------------------
# Automation monitoring
# -----------------------------

elif page == "Automation Monitor":
    st.markdown('<div class="section-title">Automation Monitor</div>', unsafe_allow_html=True)
    st.markdown('<div class="muted">Conversation sessions and n8n workflow error history.</div>', unsafe_allow_html=True)
    sessions = load_table(engine, SESSIONS_SQL, {"clinic_id": CLINIC_ID})
    errors = load_table(engine, ERRORS_SQL, {})
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### WhatsApp conversation sessions")
        if not sessions.empty:
            st.dataframe(sessions, use_container_width=True, hide_index=True)
        else:
            st.info("No conversation sessions found.")
    with c2:
        st.markdown("#### Recent workflow errors")
        if not errors.empty:
            st.dataframe(errors, use_container_width=True, hide_index=True)
        else:
            st.success("No workflow errors are currently logged.")


# -----------------------------
# Footer
# -----------------------------

st.markdown("<div style='margin-top:35px;border-top:1px solid #e5eaf1;padding-top:13px;color:#8290a3;font-size:11px'>ClinicAI Admin Dashboard · MVP · Read-only database access · Asia/Kolkata</div>", unsafe_allow_html=True)


# cd /d D:\AI-Projects\clinicai_dashboard