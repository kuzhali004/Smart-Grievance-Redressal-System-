import streamlit as st
import pickle
import pandas as pd
import re
from nltk.corpus import stopwords
import matplotlib.pyplot as plt
from database import create_table, insert_complaint, view_complaints, update_status
import random
import string


def generate_tracking_id():
    return "GRV-" + ''.join(random.choices(string.digits, k=6))


# ==============================
# ADMIN CONFIG
# ==============================
ADMIN_PASSWORD = "admin123"

DEPARTMENT_MAP = {
    "Roads": "Public Works Department",
    "Electricity": "Electricity Board",
    "Water": "Water Supply Department",
    "Health": "Public Health Department",
    "Sanitation": "Municipal Sanitation Department",
}

STATUS_COLORS = {
    "Pending": "#fbbf24",
    "In Process": "#60a5fa",
    "Resolved": "#34d399",
}

# ==============================
# PAGE CONFIG
# ==============================

st.set_page_config(
    page_title="Smart Grievance Redressal System",
    page_icon="📢",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ==============================
# GLOBAL THEME
# ==============================

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@300;400;500;600&display=swap');

    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    .stApp {
        background: radial-gradient(circle at 15% 20%, #1b1042 0%, #0a0e27 35%, #060812 100%);
        background-attachment: fixed;
        color: #e9ecff;
    }

    .stApp::before {
        content: "";
        position: fixed;
        inset: 0;
        background-image:
            linear-gradient(rgba(255,255,255,0.025) 1px, transparent 1px),
            linear-gradient(90deg, rgba(255,255,255,0.025) 1px, transparent 1px);
        background-size: 42px 42px;
        pointer-events: none;
        z-index: 0;
    }

    h1, h2, h3 {
        font-family: 'Space Grotesk', sans-serif !important;
        font-weight: 700 !important;
        letter-spacing: -0.02em;
    }

    section[data-testid="stSidebar"] { display: none !important; }
    [data-testid="collapsedControl"] { display: none !important; }

    .stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] {
        background: rgba(255,255,255,0.05) !important;
        border: 1px solid rgba(255,255,255,0.12) !important;
        border-radius: 12px !important;
        color: #eef0ff !important;
    }

    div.stButton > button {
        background: linear-gradient(90deg, #7c3aed 0%, #3b82f6 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.6rem 1.6rem;
        font-weight: 600;
        box-shadow: 0 4px 18px rgba(124, 58, 237, 0.35);
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }
    div.stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 6px 24px rgba(124, 58, 237, 0.5);
    }

    #MainMenu, footer, header {visibility: hidden;}

    /* ---------- role-select tab row: minimal accent-bar style ---------- */
    .st-key-role_tab_row button[kind="secondary"], .st-key-role_tab_row button[kind="primary"],
    .st-key-user_tab_row button[kind="secondary"], .st-key-user_tab_row button[kind="primary"],
    .st-key-admin_tab_row button[kind="secondary"], .st-key-admin_tab_row button[kind="primary"] {
        background: transparent !important;
        border: none !important;
        border-bottom: 2px solid transparent !important;
        border-radius: 0 !important;
        box-shadow: none !important;
        padding: 10px 4px !important;
        font-weight: 500 !important;
    }
    .st-key-user_tab_row button[kind="secondary"],
    .st-key-admin_tab_row button[kind="secondary"] { color: #9aa8d0 !important; }
    .st-key-user_tab_row button[kind="secondary"]:hover,
    .st-key-admin_tab_row button[kind="secondary"]:hover {
        color: #e9ecff !important;
        background: rgba(255,255,255,0.04) !important;
    }
    .st-key-user_tab_row button[kind="primary"],
    .st-key-admin_tab_row button[kind="primary"] {
        color: #c4b5fd !important;
        border-bottom: 2px solid #a78bfa !important;
        font-weight: 600 !important;
    }

    .app-header{display:flex;align-items:center;justify-content:space-between;gap:20px;padding:14px 22px;margin:-1rem -1rem 12px -1rem;background:linear-gradient(90deg,#0b1b4b,#07142f);border-bottom:1px solid rgba(100,140,255,.24);box-shadow:0 8px 30px rgba(0,0,0,.22)}
    .brand{display:flex;align-items:center;gap:12px}.brand-logo{width:44px;height:44px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:linear-gradient(135deg,#4f46e5,#2563eb);font-size:21px;box-shadow:0 0 22px rgba(59,130,246,.35)}
    .brand-title{font-family:'Space Grotesk',sans-serif;font-size:1.08rem;font-weight:700;color:#f4f7ff}.brand-subtitle{color:#9eabd4;font-size:.68rem;margin-top:2px}
    .nav-divider{height:1px;background:rgba(120,150,230,.15);margin:2px 0 20px}

    .page-title{display:flex;align-items:center;gap:14px;margin:6px 0 22px}.page-icon{width:50px;height:50px;display:flex;align-items:center;justify-content:center;border-radius:15px;background:linear-gradient(135deg,#4f46e5,#3b82f6);font-size:24px}.page-title h2{margin:0!important;color:#f4f7ff!important;font-size:1.55rem!important}.page-title p{color:#98a7d0;margin:3px 0 0;font-size:.75rem}
    .hero{min-height:260px;border-radius:22px;padding:38px 42px;margin-bottom:20px;position:relative;overflow:hidden;background:radial-gradient(circle at 78% 30%,rgba(124,58,237,.45),transparent 35%),linear-gradient(115deg,#101d59,#102b6b 48%,#0a163e);border:1px solid rgba(80,130,240,.35);box-shadow:0 18px 50px rgba(0,0,0,.28)}.hero-content{max-width:700px;position:relative;z-index:2}.hero-badge{display:inline-block;padding:5px 10px;border-radius:12px;background:linear-gradient(90deg,#7c3aed,#3b82f6);color:white;font-size:.66rem;font-weight:700;letter-spacing:.08em}.hero h1{font-size:2.5rem!important;line-height:1.08;margin:13px 0 9px!important;background:linear-gradient(90deg,#a78bfa,#60a5fa,#34d399);-webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text}.hero p{color:#aebbe2;max-width:630px;line-height:1.65;font-size:.85rem}.hero-icon{position:absolute;right:9%;top:25%;font-size:6.5rem;opacity:.17}

    .role-card{padding:28px;min-height:220px;border-radius:18px;background:linear-gradient(145deg,rgba(25,28,88,.80),rgba(8,21,58,.90));border:1px solid rgba(108,99,255,.30);box-shadow:0 12px 35px rgba(0,0,0,.24);text-align:center}
    .role-icon{width:60px;height:60px;border-radius:16px;display:flex;align-items:center;justify-content:center;background:linear-gradient(135deg,#7c3aed,#4f46e5);font-size:28px;margin:0 auto 16px}
    .role-card h3{color:#f2f5ff;margin-bottom:6px!important}
    .role-card p{color:#a7b5db;font-size:.78rem;line-height:1.6;margin-bottom:18px}

    .stat-card{min-height:110px;padding:18px;border-radius:16px;background:linear-gradient(145deg,rgba(18,48,112,.75),rgba(8,23,62,.80));border:1px solid rgba(77,130,240,.32);box-shadow:0 10px 30px rgba(0,0,0,.20)}.stat-icon{font-size:20px;margin-bottom:7px}.stat-value{font-family:'Space Grotesk',sans-serif;font-size:1.55rem;font-weight:700;color:#f4f7ff}.stat-label{color:#99a8d3;font-size:.70rem;margin-top:2px}
    .content-card,.recent-card{padding:22px;border-radius:18px;background:linear-gradient(145deg,rgba(10,30,75,.88),rgba(6,19,52,.88));border:1px solid rgba(74,123,220,.32);box-shadow:0 12px 35px rgba(0,0,0,.22);margin-bottom:20px}.card-heading{font-family:'Space Grotesk',sans-serif;color:#f1f5ff;font-size:1.02rem;font-weight:700}.card-subheading{color:#91a1cb;font-size:.70rem;margin:3px 0 15px}
    .ai-card,.admin-login-card,.admin-info-card{padding:24px;min-height:290px;border-radius:18px;background:linear-gradient(145deg,rgba(25,28,88,.80),rgba(8,21,58,.90));border:1px solid rgba(108,99,255,.30);box-shadow:0 12px 35px rgba(0,0,0,.24)}.ai-big-icon{width:52px;height:52px;border-radius:15px;display:flex;align-items:center;justify-content:center;background:linear-gradient(135deg,#7c3aed,#4f46e5);font-size:24px;margin-bottom:14px}.ai-card h3,.admin-login-card h2,.admin-info-card h3{color:#f2f5ff}.ai-card p,.admin-login-card p,.admin-info-card p{color:#a7b5db;font-size:.74rem;line-height:1.6}.ai-step{padding:9px 11px;margin-top:8px;border-radius:10px;background:rgba(255,255,255,.045);color:#c7d2f2;font-size:.70rem;border:1px solid rgba(255,255,255,.07)}
    .prediction-result{margin-top:18px;padding:20px;border-radius:16px;background:linear-gradient(120deg,rgba(16,185,129,.12),rgba(59,130,246,.10));border:1px solid rgba(52,211,153,.30)}.prediction-header{color:#7dd3fc;font-weight:700;margin-bottom:14px}.prediction-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}.prediction-grid div{padding:12px;border-radius:11px;background:rgba(255,255,255,.045)}.prediction-grid span{display:block;color:#91a0c9;font-size:.64rem}.prediction-grid strong{display:block;color:#f4f7ff;font-size:.88rem;margin-top:5px}.tracking-banner{margin-top:14px;color:#6ee7b7;font-size:.85rem}
    .status-track{position:relative;padding:18px 5px 5px;margin-top:14px}.status-track-line{position:absolute;top:31px;left:11%;right:11%;height:3px;border-radius:4px;background:linear-gradient(90deg,#22d3ee,#6366f1,#34446e)}.status-item{text-align:center;position:relative;z-index:2}.status-circle{width:31px;height:31px;margin:0 auto 8px;border-radius:50%;display:flex;align-items:center;justify-content:center;border:2px solid #43547f;background:#182852;color:#9aabd4}.status-circle.done,.status-circle.current{background:linear-gradient(135deg,#22d3ee,#4f46e5);border-color:#4dbcf7;color:white}.status-name{color:#eef2ff;font-size:.72rem;font-weight:600}.status-date{color:#7f8db8;font-size:.62rem;margin-top:3px}
    .detail-card{display:flex;gap:13px;align-items:center;padding:18px;border-radius:15px;background:rgba(255,255,255,.035);border:1px solid rgba(255,255,255,.08)}.detail-icon{width:40px;height:40px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:linear-gradient(135deg,#2563eb,#4f46e5)}.detail-card span,.detail-card strong,.detail-card small{display:block}.detail-card span{color:#8fa0cb;font-size:.66rem}.detail-card strong{color:#f2f5ff;font-size:.88rem;margin-top:4px}.detail-card small{color:#99a8d0;font-size:.63rem;margin-top:4px}.footer{text-align:center;color:#66769f;font-size:.64rem;padding:15px 0 5px}
    @media(max-width:900px){.hero h1{font-size:2rem!important}.prediction-grid{grid-template-columns:repeat(2,1fr)}}
</style>
    """,
    unsafe_allow_html=True,
)

# ==============================
# LOAD MODELS + DATA
# ==============================

sector_model = pickle.load(open("model/sector_model.pkl", "rb"))
priority_model = pickle.load(open("model/priority_model.pkl", "rb"))
tfidf = pickle.load(open("model/tfidf_vectorizer.pkl", "rb"))

df = pd.read_csv(r"C:\Users\kuzha\OneDrive\Documents\complaint redressal project\complaint dataset.csv")

stop_words = set(stopwords.words("english"))


def clean_text(text):
    text = text.lower()
    text = re.sub(r'[^a-z\s]', '', text)
    words = text.split()
    words = [word for word in words if word not in stop_words]
    return " ".join(words)


def live_df():
    rows = view_complaints()
    cols = ["id", "tracking_id", "complaint", "sector", "priority", "department", "status"]
    return pd.DataFrame(rows, columns=cols) if rows else pd.DataFrame(columns=cols)


# ==============================
# APP STATE
# ==============================

if "stage" not in st.session_state:
    st.session_state.stage = "login"          # login | user | admin_auth | admin
if "user_tab" not in st.session_state:
    st.session_state.user_tab = "New Complaint"
if "admin_tab" not in st.session_state:
    st.session_state.admin_tab = "Update Status"
if "admin_authenticated" not in st.session_state:
    st.session_state.admin_authenticated = False


def go(stage):
    st.session_state.stage = stage
    st.rerun()


st.markdown("""
<div class="app-header">
  <div class="brand"><div class="brand-logo">📢</div><div><div class="brand-title">Smart Grievance Redressal System</div><div class="brand-subtitle">AI-powered complaint classification and routing</div></div></div>
</div>
""", unsafe_allow_html=True)

# ==============================
# STAGE: LOGIN — CHOOSE ROLE
# ==============================
if st.session_state.stage == "login":

    st.markdown("""
    <div class="hero"><div class="hero-content"><div class="hero-badge">WELCOME TO</div><h1>Smart Grievance<br>Redressal System</h1><p>Choose how you'd like to continue. Citizens can file and track complaints. Staff can review and update complaint status.</p></div><div class="hero-icon">⚖️</div></div>
    """, unsafe_allow_html=True)

    c1, c2 = st.columns(2, gap="large")

    with c1:
        st.markdown('<div class="role-card"><div class="role-icon">👤</div><h3>User Login</h3><p>File a new complaint or track an existing one using your tracking ID.</p></div>', unsafe_allow_html=True)
        if st.button("Continue as User", key="go_user", use_container_width=True):
            go("user")

    with c2:
        st.markdown('<div class="role-card"><div class="role-icon">🔐</div><h3>Admin Login</h3><p>Authorized staff can update complaint status and view sector analytics.</p></div>', unsafe_allow_html=True)
        if st.button("Continue as Admin", key="go_admin", use_container_width=True):
            go("admin_auth")

# ==============================
# STAGE: USER — NEW COMPLAINT / TRACK COMPLAINT
# ==============================
elif st.session_state.stage == "user":

    top = st.columns([5, 1])
    with top[1]:
        if st.button("← Log out", key="user_logout", use_container_width=True):
            go("login")

    with st.container(key="user_tab_row"):
        tabs = st.columns(2, gap="small")
        tab_items = [("📝", "New Complaint"), ("🔎", "Track Complaint")]
        for col, (icon, label) in zip(tabs, tab_items):
            with col:
                if st.button(f"{icon}  {label}", key=f"user_tab_{label}", use_container_width=True,
                             type="primary" if st.session_state.user_tab == label else "secondary"):
                    st.session_state.user_tab = label
                    st.rerun()
    st.markdown('<div class="nav-divider"></div>', unsafe_allow_html=True)

    # ---------- NEW COMPLAINT ----------
    if st.session_state.user_tab == "New Complaint":
        st.markdown('<div class="page-title"><div class="page-icon">📝</div><div><h2>File a New Complaint</h2><p>Enter the details below to predict sector, department and priority.</p></div></div>', unsafe_allow_html=True)
        form = st.container()
        with form:
            st.markdown('<div class="content-card"><div class="card-heading">Complaint Details</div><div class="card-subheading">Describe the issue clearly.</div>', unsafe_allow_html=True)
            complaint = st.text_area("Complaint Description *", height=180, placeholder="Type your complaint here...", key="new_complaint")
            c1, c2, c3 = st.columns(3)
            with c1: st.selectbox("State", ["Tamil Nadu", "Kerala", "Karnataka", "Andhra Pradesh"], key="state")
            with c2: st.selectbox("District", ["Theni", "Madurai", "Coimbatore", "Chennai", "Dindigul"], key="district")
            with c3: st.selectbox("City / Area", ["Town", "Municipality", "Corporation", "Village"], key="city")

            if st.button("✨  Predict & Submit Complaint", key="predict_submit"):
                if not complaint.strip():
                    st.warning("Please enter your complaint first.")
                else:
                    vector = tfidf.transform([clean_text(complaint)])
                    sector = sector_model.predict(vector)[0]
                    priority = priority_model.predict(vector)[0]
                    sc = max(sector_model.predict_proba(vector)[0]) * 100
                    pc = max(priority_model.predict_proba(vector)[0]) * 100
                    department = DEPARTMENT_MAP.get(sector, "Unknown")
                    create_table()
                    tid = generate_tracking_id()
                    insert_complaint(tid, complaint, sector, priority, department)
                    st.session_state.last_prediction = {
                        "sector": sector, "priority": priority, "department": department,
                        "confidence": max(sc, pc), "tracking_id": tid,
                    }
                    st.success("Complaint submitted successfully.")

            r = st.session_state.get("last_prediction")
            if r:
                st.markdown(
                    f'<div class="prediction-result"><div class="prediction-header">🤖 AI Prediction Result</div>'
                    f'<div class="prediction-grid"><div><span>Predicted Sector</span><strong>{r["sector"]}</strong></div>'
                    f'<div><span>Department</span><strong>{r["department"]}</strong></div>'
                    f'<div><span>Priority</span><strong>{r["priority"]}</strong></div>'
                    f'<div><span>Confidence</span><strong>{r["confidence"]:.1f}%</strong></div></div>'
                    f'<div class="tracking-banner">Tracking ID: <b>{r["tracking_id"]}</b></div></div>',
                    unsafe_allow_html=True,
                )
            st.markdown('</div>', unsafe_allow_html=True)

    # ---------- TRACK COMPLAINT ----------
    elif st.session_state.user_tab == "Track Complaint":
        st.markdown('<div class="page-title"><div class="page-icon">🔎</div><div><h2>Track Your Complaint</h2><p>Enter your tracking ID to check the latest status.</p></div></div>', unsafe_allow_html=True)
        s, b = st.columns([5, 1])
        with s:
            tid = st.text_input("Tracking ID", placeholder="Enter Tracking ID (e.g., GRV-123456)", key="tracking_id")
        with b:
            st.markdown('<br>', unsafe_allow_html=True)
            search = st.button("🔍 Search", key="search_tracking", use_container_width=True)

        if search:
            found = next((row for row in view_complaints() if str(row[1]).strip().lower() == tid.strip().lower()), None)
            st.session_state.tracked = found

        row = st.session_state.get("tracked")
        if row:
            status = row[6] if len(row) > 6 and row[6] else "Pending"
            steps = ["Submitted", "Assigned", "In Process", "Resolved"]
            idx = {"Pending": 0, "Assigned": 1, "In Process": 2, "Resolved": 3}.get(status, 0)

            st.markdown('<div class="content-card"><div class="card-heading">📍 Complaint Status</div><div class="status-track"><div class="status-track-line"></div>', unsafe_allow_html=True)
            cc = st.columns(4)
            for i, (col, step) in enumerate(zip(cc, steps)):
                with col:
                    state = "done" if i < idx else "current" if i == idx else ""
                    icon = "✓" if i < idx else "●" if i == idx else "○"
                    txt = "Completed" if i < idx else "Current" if i == idx else "Pending"
                    st.markdown(f'<div class="status-item"><div class="status-circle {state}">{icon}</div><div class="status-name">{step}</div><div class="status-date">{txt}</div></div>', unsafe_allow_html=True)
            st.markdown('</div></div>', unsafe_allow_html=True)

            status_color = STATUS_COLORS.get(status, "#9099c4")
            x, y = st.columns(2)
            with x:
                st.markdown(f'<div class="detail-card"><div class="detail-icon">🏢</div><div><span>Department</span><strong>{row[5]}</strong><small>Sector: {row[3]} &nbsp; | &nbsp; Priority: {row[4]}</small></div></div>', unsafe_allow_html=True)
            with y:
                st.markdown(f'<div class="detail-card"><div class="detail-icon">🔔</div><div><span>Current Status</span><strong style="color:{status_color};">{status}</strong><small>Complaint: {row[2][:60]}{"..." if len(row[2])>60 else ""}</small></div></div>', unsafe_allow_html=True)
        elif search:
            st.error("Tracking ID not found. Please check the ID and try again.")

# ==============================
# STAGE: ADMIN AUTH
# ==============================
elif st.session_state.stage == "admin_auth":

    top = st.columns([5, 1])
    with top[1]:
        if st.button("← Back", key="admin_back", use_container_width=True):
            go("login")

    st.markdown('<div class="page-title"><div class="page-icon">🔐</div><div><h2>Admin Login</h2><p>Authorized staff only.</p></div></div>', unsafe_allow_html=True)

    a, b = st.columns(2, gap="large")
    with a:
        st.markdown('<div class="admin-login-card"><div class="ai-big-icon">🔐</div><h2>Admin Access</h2><p>Enter the administrator password to continue.</p>', unsafe_allow_html=True)
        pw = st.text_input("Password", type="password", key="admin_pw")
        login = st.button("🔓 Login", key="admin_login", use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
        if login:
            if pw == ADMIN_PASSWORD:
                st.session_state.admin_authenticated = True
                go("admin")
            else:
                st.error("Incorrect password")
    with b:
        st.markdown(
            '<div class="admin-info-card"><div class="ai-big-icon">🛡️</div><h3>Administrator Controls</h3>'
            '<p>After login you can:</p>'
            '<div class="ai-step">✓ Update complaint status</div>'
            '<div class="ai-step">✓ View sector-wise analytics</div>'
            '<div class="ai-step">✓ Monitor pending and high-priority cases</div></div>',
            unsafe_allow_html=True,
        )

# ==============================
# STAGE: ADMIN — UPDATE STATUS / ANALYTICS
# ==============================
elif st.session_state.stage == "admin":

    if not st.session_state.admin_authenticated:
        go("admin_auth")

    top = st.columns([5, 1])
    with top[1]:
        if st.button("🚪 Log out", key="admin_logout", use_container_width=True):
            st.session_state.admin_authenticated = False
            go("login")

    with st.container(key="admin_tab_row"):
        tabs = st.columns(2, gap="small")
        tab_items = [("💾", "Update Status"), ("📊", "Analytics")]
        for col, (icon, label) in zip(tabs, tab_items):
            with col:
                if st.button(f"{icon}  {label}", key=f"admin_tab_{label}", use_container_width=True,
                             type="primary" if st.session_state.admin_tab == label else "secondary"):
                    st.session_state.admin_tab = label
                    st.rerun()
    st.markdown('<div class="nav-divider"></div>', unsafe_allow_html=True)

    # ---------- UPDATE STATUS ----------
    if st.session_state.admin_tab == "Update Status":
        st.markdown('<div class="page-title"><div class="page-icon">💾</div><div><h2>Update Complaint Status</h2><p>Review complaints and change their current status.</p></div></div>', unsafe_allow_html=True)

        d = live_df()
        if not d.empty:
            d["status"] = d["status"].fillna("Pending")
            c1, c2, c3 = st.columns(3)
            with c1: st.metric("Total Complaints", len(d))
            with c2: st.metric("Pending", int((d.status == "Pending").sum()))
            with c3: st.metric("High Priority", int((d.priority.astype(str).str.lower() == "high").sum()))

            st.markdown('<div class="content-card"><div class="card-heading">📋 Complaint Management</div><div class="card-subheading">Review and update complaint status.</div>', unsafe_allow_html=True)
            st.dataframe(d[["tracking_id", "sector", "department", "priority", "status"]], use_container_width=True, hide_index=True)

            selected = st.selectbox("Select Tracking ID", d.tracking_id.tolist(), key="admin_selected")
            current = d.loc[d.tracking_id == selected, "status"].iloc[0]
            choices = ["Pending", "In Process", "Resolved"]
            new = st.selectbox("New Status", choices, index=choices.index(current) if current in choices else 0, key="new_status")

            if st.button("💾 Update Complaint Status", key="update_status_btn"):
                update_status(selected, new)
                st.success(f"{selected} updated to '{new}'.")
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.info("No complaints are available in the database yet.")

    # ---------- ANALYTICS ----------
    elif st.session_state.admin_tab == "Analytics":
        st.markdown('<div class="page-title"><div class="page-icon">📊</div><div><h2>Sector Analytics</h2><p>Live complaint distribution and priority breakdown.</p></div></div>', unsafe_allow_html=True)

        d = live_df()
        total = len(d)
        resolved = int((d.status == "Resolved").sum()) if total else 0
        pending = int((d.status == "Pending").sum()) if total else 0
        high = int((d.priority.astype(str).str.lower() == "high").sum()) if total else 0

        cols = st.columns(4)
        for c, icon, val, label in zip(cols, ["📄", "✓", "🕐", "⚠️"], [total, resolved, pending, high], ["Total Complaints", "Resolved", "Pending", "High Priority"]):
            with c:
                st.markdown(f'<div class="stat-card"><div class="stat-icon">{icon}</div><div class="stat-value">{val}</div><div class="stat-label">{label}</div></div>', unsafe_allow_html=True)

        if total:
            a, b = st.columns(2, gap="large")
            with a:
                st.markdown('<div class="content-card"><div class="card-heading">📊 Complaints by Sector</div>', unsafe_allow_html=True)
                fig = plt.figure(figsize=(7, 4), facecolor="none")
                ax = plt.gca(); ax.set_facecolor("none")
                d.sector.value_counts().plot(kind="bar", ax=ax, color="#6366f1")
                ax.tick_params(colors="#aeb9dc", labelsize=8); ax.set_xlabel(""); ax.set_ylabel("")
                fig.tight_layout(); st.pyplot(fig, transparent=True, use_container_width=True); plt.close(fig)
                st.markdown('</div>', unsafe_allow_html=True)
            with b:
                st.markdown('<div class="content-card"><div class="card-heading">🥧 Complaint Priority</div>', unsafe_allow_html=True)
                fig = plt.figure(figsize=(7, 4), facecolor="none")
                ax = plt.gca()
                d.priority.value_counts().plot(kind="pie", autopct="%1.0f%%", startangle=90, ax=ax, textprops={"color": "#dce3ff", "fontsize": 9})
                ax.set_ylabel("")
                fig.tight_layout(); st.pyplot(fig, transparent=True, use_container_width=True); plt.close(fig)
                st.markdown('</div>', unsafe_allow_html=True)

            st.markdown('<div class="content-card"><div class="card-heading">📋 All Registered Complaints</div>', unsafe_allow_html=True)
            st.dataframe(d[["tracking_id", "sector", "priority", "department", "status"]], use_container_width=True, hide_index=True)
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.info("No complaints have been registered yet.")

st.markdown('<div class="footer">Smart Grievance Redressal System &nbsp;•&nbsp; TF-IDF + Logistic Regression &nbsp;•&nbsp; AI-Powered Complaint Classification and Routing</div>', unsafe_allow_html=True)