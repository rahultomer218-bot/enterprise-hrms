import streamlit as st
import mysql.connector

from database import get_employee_count
from modules.employee import show_employee_module
from modules.attendance import show_attendance_module
from modules.leave import show_leave_module
from modules.payroll import show_payroll_module
from modules.performance import show_performance_module
from modules.training import show_training_module
from modules.certificates import show_certificates_module
from modules.candidate import show_candidate_module
from modules.job_openings import show_job_openings_module
from modules.interview import show_interview_module
from modules.interview_feedback import show_interview_feedback
from modules.offer_letter import show_offer_letter_module  # NAYA IMPORT


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Tomer Softwares - HRMS",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# DATABASE CONNECTION
# =========================================================

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="rahul@12345",
    database="enterprise_hrms"
)

cursor = db.cursor()


# =========================================================
# SESSION STATE
# =========================================================

if "selected_module" not in st.session_state:
    st.session_state.selected_module = "Dashboard"

if "employee_action" not in st.session_state:
    st.session_state.employee_action = None

if "attendance_action" not in st.session_state:
    st.session_state.attendance_action = None

if "uploaded_photo" not in st.session_state:
    st.session_state.uploaded_photo = None

if "leave_action" not in st.session_state:
    st.session_state.leave_action = None

if "payroll_action" not in st.session_state:
    st.session_state.payroll_action = None


# =========================================================
# NAV CONFIG
# =========================================================

NAV_KEY_MAP = {
    "Dashboard": "dashboard_button",
    "Employees": "employees_button",
    "Attendance": "attendance_button",
    "Leave": "leave_button",
    "Payroll": "payroll_button",
    "Performance": "performance_button",
    "Training": "training_button",
    "Certificates": "certificate_button",
    "Candidates": "candidates_button",
    "Job Openings": "job_openings_button",
    "Interview": "interview_button",
    "Interview Feedback": "interview_feedback_button",
    "Offer Letter": "offer_letter_button"
}

active_key = NAV_KEY_MAP.get(
    st.session_state.selected_module,
    "dashboard_button"
)


# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown("""
<style>

    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    .stApp {
        background: linear-gradient(180deg, #f4f7fb 0%, #eef2f9 100%);
    }

    .block-container {
        padding-top: 1.75rem;
        padding-bottom: 2rem;
        max-width: 1400px;
    }

    #MainMenu, header[data-testid="stHeader"] {
        background: transparent;
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #062542 0%, #08315a 100%);
        border-right: 1px solid rgba(255,255,255,0.06);
    }

    section[data-testid="stSidebar"] > div {
        padding-top: 1.6rem;
    }

    section[data-testid="stSidebar"] .block-container {
        padding-top: 0;
    }

    .sidebar-brand {
        text-align: center;
        padding: 4px 10px 20px 10px;
        border-bottom: 1px solid rgba(255,255,255,0.10);
        margin-bottom: 18px;
    }

    .sidebar-company-name {
        color: #ffffff;
        font-size: 21px;
        font-weight: 900;
        letter-spacing: 1.4px;
        margin-bottom: 4px;
    }

    .sidebar-company-subtitle {
        color: #7fa8d1;
        font-size: 10.5px;
        font-weight: 700;
        letter-spacing: 2px;
    }

    .sidebar-upload-label {
        color: #cfe0f2;
        font-size: 13px;
        font-weight: 700;
        letter-spacing: 0.3px;
        margin-bottom: 8px;
        padding-left: 2px;
    }

    .sidebar-nav-label {
        color: #6f93b8;
        font-size: 10.5px;
        font-weight: 800;
        letter-spacing: 1.8px;
        margin: 6px 2px 10px 2px;
    }

    section[data-testid="stSidebar"] div[class*="st-key-"] .stButton > button {
        width: 100% !important;
        min-height: 46px !important;
        background-color: #ffffff !important;
        color: #062542 !important;
        border: none !important;
        border-radius: 10px !important;
        font-size: 14px !important;
        font-weight: 700 !important;
        margin-bottom: 6px !important;
        padding: 8px 16px 8px 46px !important;
        text-align: left !important;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.14) !important;
        transition: background-color 0.15s ease, box-shadow 0.15s ease,
                    transform 0.15s ease !important;
        position: relative !important;
    }

    section[data-testid="stSidebar"] div[class*="st-key-"] .stButton > button p {
        color: #062542 !important;
        font-size: 14px !important;
        font-weight: 700 !important;
        margin: 0 !important;
    }

    section[data-testid="stSidebar"] div[class*="st-key-"] .stButton > button::before {
        position: absolute;
        left: 12px;
        top: 50%;
        transform: translateY(-50%);
        width: 24px;
        height: 24px;
        border-radius: 50%;
        background: #eaf3ff;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 12.5px;
        line-height: 1;
        transition: background-color 0.15s ease;
    }

    .st-key-dashboard_button .stButton > button::before {
        content: "🏠";
    }

    .st-key-employees_button .stButton > button::before {
        content: "👥";
    }

    .st-key-attendance_button .stButton > button::before {
        content: "🗓️";
    }

    .st-key-leave_button .stButton > button::before {
        content: "🌴";
    }

    .st-key-payroll_button .stButton > button::before {
        content: "💵";
    }

    .st-key-performance_button .stButton > button::before {
        content: "📈";
    }

    .st-key-training_button .stButton > button::before {
        content: "🎓";
    }

    .st-key-certificate_button .stButton > button::before {
        content: "🏅";
    }

    .st-key-candidate_button .stButton > button::before {
        content: "👤";
    }

    .st-key-job_openings_button .stButton > button::before {
        content: "💼";
    }

    .st-key-interview_button .stButton > button::before {
        content: "🎤";
    }
    .st-key-offer_letter_button .stButton > button::before {
        content: "📜";
    }
    .st-key-interview_feedback_button .stButton > button::before {
    content: "📝";
   }

    section[data-testid="stSidebar"] div[class*="st-key-"] .stButton > button:hover {
        background-color: #eaf3ff !important;
        box-shadow: 0 5px 14px rgba(0,0,0,0.22) !important;
        transform: translateX(5px) !important;
        cursor: pointer !important;
    }

    section[data-testid="stSidebar"] div[class*="st-key-"] .stButton > button:hover p {
        color: #062542 !important;
    }

    section[data-testid="stSidebar"] div[class*="st-key-"] .stButton > button:active {
        transform: translateX(3px) scale(0.99) !important;
    }

    .st-key-{ACTIVE_KEY} .stButton > button {
        background: linear-gradient(90deg, #1c7cff 0%, #3a94ff 100%) !important;
        box-shadow: 0 5px 16px rgba(28,124,255,0.5) !important;
    }

    .st-key-{ACTIVE_KEY} .stButton > button p {
        color: #ffffff !important;
    }

    .st-key-{ACTIVE_KEY} .stButton > button::before {
        background: rgba(255,255,255,0.28) !important;
    }

    .st-key-{ACTIVE_KEY} .stButton > button:hover {
        transform: translateX(0) !important;
    }

    section[data-testid="stSidebar"] [data-testid="stFileUploader"] {
        background-color: rgba(255,255,255,0.97);
        border: 1px dashed #b9d3ef;
        border-radius: 10px;
        padding: 10px;
        margin-bottom: 20px;
    }

    section[data-testid="stSidebar"] [data-testid="stFileUploader"] * {
        color: #062542 !important;
    }

    section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] {
        background-color: transparent;
    }

    section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button {
        background-color: #062542 !important;
        color: #ffffff !important;
        border-radius: 8px !important;
        border: none !important;
        font-weight: 700 !important;
        transition: background-color 0.15s ease !important;
    }

    section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button:hover {
        background-color: #0d3f70 !important;
    }

    section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button p {
        color: #ffffff !important;
    }

    section[data-testid="stSidebar"] hr {
        border-color: rgba(255,255,255,0.12);
    }

    section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
        color: #7d9dc0 !important;
        text-align: center;
        font-size: 11px !important;
    }

    .header-card {
        background: #ffffff;
        border: 1px solid #e6ecf5;
        border-radius: 16px;
        padding: 22px 28px;
        box-shadow: 0 6px 24px rgba(15, 40, 80, 0.06);
        margin-bottom: 6px;
    }

    .company-title {
        color: #062542;
        font-size: 38px;
        font-weight: 900;
        letter-spacing: 0.5px;
        line-height: 1.1;
        margin-bottom: 6px;
    }

    .company-subtitle {
        color: #64748b;
        font-size: 15px;
        font-weight: 500;
    }

    .logo-box {
        background: linear-gradient(135deg, #062542 0%, #0d3f70 100%);
        color: white;
        width: 72px;
        height: 72px;
        border-radius: 16px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 24px;
        font-weight: 900;
        letter-spacing: 0.5px;
        box-shadow: 0 6px 16px rgba(6, 37, 66, 0.35);
    }

    .profile-wrap {
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 6px;
    }

    .photo-label {
        color: #94a3b8;
        font-size: 10.5px;
        font-weight: 800;
        letter-spacing: 1.4px;
        text-align: center;
    }

    .profile-placeholder {
        width: 96px;
        height: 96px;
        border-radius: 50%;
        background: linear-gradient(135deg, #dbe7f5 0%, #c4d8ee 100%);
        display: flex;
        align-items: center;
        justify-content: center;
        color: #5b7fa6;
        font-size: 34px;
        border: 3px solid #eef2f9;
        box-shadow: 0 4px 14px rgba(0,0,0,0.06);
    }

    .page-title {
        color: #0f172a;
        font-size: 30px;
        font-weight: 800;
        margin-top: 8px;
        margin-bottom: 2px;
    }

    .page-subtitle {
        color: #64748b;
        font-size: 14.5px;
        margin-bottom: 22px;
    }

    .dashboard-card {
        background: #ffffff;
        border: 1px solid #e9eef6;
        border-left: 4px solid #1c7cff;
        border-radius: 14px;
        padding: 20px 22px;
        min-height: 122px;
        box-shadow: 0 4px 16px rgba(15, 40, 80, 0.05);
        transition: transform 0.18s ease, box-shadow 0.18s ease;
    }

    .dashboard-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 10px 26px rgba(15, 40, 80, 0.11);
    }

    .card-icon {
        font-size: 24px;
        margin-bottom: 10px;
        width: 42px;
        height: 42px;
        display: flex;
        align-items: center;
        justify-content: center;
        background: #eaf3ff;
        border-radius: 10px;
    }

    .card-title {
        color: #64748b;
        font-size: 13px;
        font-weight: 700;
        letter-spacing: 0.2px;
        text-transform: uppercase;
    }

    .card-value {
        color: #062542;
        font-size: 30px;
        font-weight: 800;
        margin-top: 4px;
    }

    div[data-testid="stMainBlockContainer"] .stButton > button {
        min-height: 42px !important;
        border-radius: 9px !important;
        border: 1px solid #d7e0ea !important;
        background-color: white !important;
        color: #062542 !important;
        font-weight: 700 !important;
        font-size: 14px !important;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04) !important;
        transition: background-color 0.15s ease, box-shadow 0.15s ease,
                    border-color 0.15s ease, transform 0.15s ease !important;
    }

    div[data-testid="stMainBlockContainer"] .stButton > button p {
        color: #062542 !important;
        font-weight: 700 !important;
    }

    div[data-testid="stMainBlockContainer"] .stButton > button:hover {
        background-color: #eef5fc !important;
        border-color: #8db5dc !important;
        box-shadow: 0 5px 12px rgba(15,40,80,0.12) !important;
        transform: translateY(-2px) !important;
    }

    div[data-testid="stMainBlockContainer"] .stButton > button:active {
        transform: translateY(0) !important;
    }

    div[data-testid="stAlertContainer"] {
        border-radius: 12px !important;
        border: 1px solid #d7e6fb !important;
        padding: 16px 18px !important;
    }

    div[data-testid="stAlertContainer"] p {
        font-size: 14.5px !important;
    }

    h3, .stSubheader p {
        color: #0f172a !important;
        font-weight: 800 !important;
    }

    hr {
        margin-top: 18px !important;
        margin-bottom: 18px !important;
        border-color: #e2e8f0 !important;
    }

    .footer-text {
        color: #94a3b8;
        font-size: 12px;
        text-align: center;
        margin-top: 14px;
        letter-spacing: 0.3px;
    }

</style>
""".replace("{ACTIVE_KEY}", active_key), unsafe_allow_html=True)


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    st.markdown(
        """
        <div class="sidebar-brand">
            <div class="sidebar-company-name">TOMER SOFTWARES</div>
            <div class="sidebar-company-subtitle">ENTERPRISE HRMS</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # -----------------------------------------------------
    # PHOTO UPLOAD
    # -----------------------------------------------------

    st.markdown(
        '<div class="sidebar-upload-label">📷 Upload Your Photo</div>',
        unsafe_allow_html=True
    )

    photo = st.file_uploader(
        "Choose your photo",
        type=["jpg", "jpeg", "png"],
        label_visibility="collapsed"
    )

    if photo is not None:
        st.session_state.uploaded_photo = photo

    st.markdown(
        '<div class="sidebar-nav-label">MAIN MENU</div>',
        unsafe_allow_html=True
    )

    # -----------------------------------------------------
    # NAVIGATION
    # -----------------------------------------------------

    if st.button(
        "Dashboard",
        key="dashboard_button",
        use_container_width=True
    ):

        st.session_state.selected_module = "Dashboard"
        st.session_state.employee_action = None
        st.rerun()

    if st.button(
        "Employees",
        key="employees_button",
        use_container_width=True
    ):

        st.session_state.selected_module = "Employees"
        st.rerun()

    if st.button(
        "Attendance",
        key="attendance_button",
        use_container_width=True
    ):

        st.session_state.selected_module = "Attendance"
        st.rerun()

    if st.button(
        "Leave",
        key="leave_button",
        use_container_width=True
    ):

        st.session_state.selected_module = "Leave"
        st.rerun()

    if st.button(
        "Payroll",
        key="payroll_button",
        use_container_width=True
    ):

        st.session_state.selected_module = "Payroll"
        st.session_state.payroll_action = None
        st.rerun()

    if st.button(
        "Performance",
        key="performance_button",
        use_container_width=True
    ):

        st.session_state.selected_module = "Performance"
        st.rerun()

    if st.button(
        "Training",
        key="training_button",
        use_container_width=True
    ):

        st.session_state.selected_module = "Training"
        st.rerun()

    if st.button(
        "Certificates",
        key="certificate_button",
        use_container_width=True
    ):

        st.session_state.selected_module = "Certificates"
        st.rerun()

    if st.button(
        "Candidate",
        key="candidates_button",
        use_container_width=True
    ):

        st.session_state.selected_module = "Candidate"
        st.rerun()

    if st.button(
        "Job Openings",
        key="job_openings_button",
        use_container_width=True
    ):

        st.session_state.selected_module = "Job Openings"
        st.rerun()

    if st.button(
        "Interview",
        key="interview_button",
        use_container_width=True
    ):

        st.session_state.selected_module = "Interview"
        st.rerun()
    if st.button(
       "Interview Feedback",
       key="interview_feedback_button",
       use_container_width=True
   ):

        st.session_state.selected_module = "Interview Feedback"
        st.rerun()

    if st.button(
        "Offer Letter",
        key="offer_letter_button",
        use_container_width=True
    ):
        st.session_state.selected_module = "Offer Letter"
        st.rerun()
    # -----------------------------------------------------
    # SIDEBAR FOOTER
    # -----------------------------------------------------

    st.write("")
    st.divider()

    st.caption("© 2026 Tomer Softwares")
    st.caption("Enterprise HRMS")


# =========================================================
# HEADER
# =========================================================

st.markdown(
    '<div class="header-card">',
    unsafe_allow_html=True
)

logo_col, company_col, photo_col = st.columns(
    [1.1, 6.5, 1.4]
)


# ---------------------------------------------------------
# LOGO
# ---------------------------------------------------------

with logo_col:

    st.markdown(
        '<div class="logo-box">TS</div>',
        unsafe_allow_html=True
    )


# ---------------------------------------------------------
# COMPANY NAME
# ---------------------------------------------------------

with company_col:

    st.markdown(
        '<div class="company-title">TOMER SOFTWARES</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="company-subtitle">'
        'Enterprise Human Resource Management System'
        '</div>',
        unsafe_allow_html=True
    )


# ---------------------------------------------------------
# PHOTO
# ---------------------------------------------------------

with photo_col:

    if st.session_state.uploaded_photo is not None:

        st.image(
            st.session_state.uploaded_photo,
            width=96
        )

    else:

        st.markdown(
            """
            <div class="profile-wrap">
                <div class="photo-label">YOUR PHOTO</div>
                <div class="profile-placeholder">👤</div>
            </div>
            """,
            unsafe_allow_html=True
        )


st.markdown(
    '</div>',
    unsafe_allow_html=True
)

st.write("")


# =========================================================
# SELECTED MODULE
# =========================================================

module = st.session_state.selected_module


# =========================================================
# DASHBOARD
# =========================================================

if module == "Dashboard":

    employee_count = get_employee_count()

    cursor.execute(
        "SELECT COUNT(*) FROM employee"
    )

    employee_count = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM attendance"
    )

    attendance_count = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM payroll"
    )

    payroll_count = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM employee_training"
    )

    training_count = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM candidate"
    )

    candidate_count = cursor.fetchone()[0]

    cursor.execute(
        """
        SELECT COUNT(*)
        FROM job_openings
        WHERE status = 'Open'
        """
    )

    job_opening_count = cursor.fetchone()[0]

    cursor = db.cursor()

    cursor.execute(
        """
        SELECT COUNT(*)
        FROM interview_schedule
        """
    )

    interview_count = cursor.fetchone()[0]

    cursor.close()

    cursor = db.cursor()

    cursor.execute("""
    SELECT COUNT(*)
    FROM interview_schedule
    """)

    interview_count = cursor.fetchone()[0]

    cursor.execute("""
    SELECT COUNT(*)
    FROM interview_feedback
    """)

    feedback_count = cursor.fetchone()[0]

    cursor.close()

    cursor = db.cursor()
    cursor.execute("SELECT COUNT(*) FROM offer_letter")
    offer_letter_count = cursor.fetchone()[0]
    cursor.close()



    
    st.markdown(
        '<div class="page-title">Dashboard</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="page-subtitle">'
        'Welcome to Tomer Softwares Enterprise HRMS'
        '</div>',
        unsafe_allow_html=True
    )

    # -----------------------------------------------------
    # DASHBOARD CARDS
    # -----------------------------------------------------

    card1, card2, card3, card4, card5, card6, card7, card8,card9 = st.columns(9)

    with card1:

        st.markdown(
            f"""
            <div class="dashboard-card">
                <div class="card-icon">👨‍💼</div>
                <div class="card-title">TOTAL EMPLOYEES</div>
                <div class="card-value">{employee_count}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with card2:

        st.markdown(
            f"""
            <div class="dashboard-card">
                <div class="card-icon">📅</div>
                <div class="card-title">Attendance</div>
                <div class="card-value">{attendance_count}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with card3:

        st.markdown(
            f"""
            <div class="dashboard-card">
                <div class="card-icon">💰</div>
                <div class="card-title">Payroll</div>
                <div class="card-value">{payroll_count}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with card4:

        st.markdown(
            f"""
            <div class="dashboard-card">
                <div class="card-icon">🎓</div>
                <div class="card-title">Training</div>
                <div class="card-value">{training_count}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with card5:

        st.markdown(
            f"""
            <div class="dashboard-card">
                <div class="card-icon">👤</div>
                <div class="card-title">CANDIDATES</div>
                <div class="card-value">{candidate_count}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with card6:

        st.markdown(
            f"""
            <div class="dashboard-card">
                <div class="card-icon">💼</div>
                <div class="card-title">OPEN JOBS</div>
                <div class="card-value">{job_opening_count}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with card7:

        st.markdown(
            f"""
            <div class="dashboard-card">
                <div class="card-icon">🎤</div>
                <div class="card-title">INTERVIEW SCHEDULE</div>
                <div class="card-value">{interview_count}</div>
            </div>
            """,
            unsafe_allow_html=True
        )
    with card8:

        st.markdown(
        f"""
        <div class="dashboard-card">
            <div class="card-icon">📝</div>
            <div class="card-title">FEEDBACK</div>
            <div class="card-value">{feedback_count}</div>
        </div>
        """,
        unsafe_allow_html=True
      ) 

    with card9:
        st.markdown(
            f"""
            <div class="dashboard-card">
                <div class="card-icon">📜</div>
                <div class="card-title">OFFER LETTERS</div>
                <div class="card-value">{offer_letter_count}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.write("")

    st.subheader("Enterprise HRMS")

    st.info(
        "Dashboard is ready. In the next step we will connect "
        "this dashboard with the enterprise_hrms MySQL database."
    )


# =========================================================
# EMPLOYEES
# =========================================================

elif module == "Employees":

    show_employee_module()


# =========================================================
# ATTENDANCE
# =========================================================

elif module == "Attendance":

    show_attendance_module()


# =========================================================
# LEAVE
# =========================================================

elif module == "Leave":

    show_leave_module()


# =========================================================
# PAYROLL
# =========================================================

elif module == "Payroll":

    show_payroll_module()


# =========================================================
# PERFORMANCE
# =========================================================

elif module == "Performance":

    show_performance_module(db)


# =========================================================
# TRAINING
# =========================================================

elif module == "Training":

    show_training_module(db)


# =========================================================
# CERTIFICATES
# =========================================================

elif module == "Certificates":

    show_certificates_module(db)


# =========================================================
# CANDIDATE
# =========================================================

elif module == "Candidate":

    show_candidate_module(db)


# =========================================================
# JOB OPENINGS
# =========================================================

elif module == "Job Openings":

    show_job_openings_module(db)


# =========================================================
# INTERVIEW
# =========================================================

elif module == "Interview":

    show_interview_module(db)

# =========================================================
# INTERVIEW F
# =========================================================

elif module == "Interview Feedback":

    show_interview_feedback(db)

# =========================================================
# OFFER LETTER
# =========================================================

elif module == "Offer Letter":

    show_offer_letter_module(db)


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.markdown(
    '<div class="footer-text">'
    'TOMER SOFTWARES © 2026 &nbsp;•&nbsp; '
    'Enterprise Human Resource Management System'
    '</div>',
    unsafe_allow_html=True
)