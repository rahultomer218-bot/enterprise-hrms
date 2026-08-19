import mysql.connector
from datetime import date
from io import BytesIO
from pathlib import Path
import os

import streamlit as st
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import qrcode


# =============================================================
# PATHS
# =============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
LOGO_PATH = BASE_DIR / "assets" / "logo.png"


# =============================================================
# OPTIONAL FONT
# =============================================================

def get_signature_font():
    """
    Uses an italic font for the CEO name.
    Falls back to Helvetica-Oblique if the system font is unavailable.
    """
    font_candidates = [
        "/usr/share/fonts/truetype/lato/Lato-Italic.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf",
        "/System/Library/Fonts/Supplemental/Brush Script.ttf",
    ]

    for font_path in font_candidates:
        if os.path.exists(font_path):
            try:
                pdfmetrics.registerFont(
                    TTFont("CertificateSignature", font_path)
                )
                return "CertificateSignature"
            except Exception:
                pass

    return "Helvetica-Oblique"


# =============================================================
# CERTIFICATE NUMBER
# =============================================================

def create_certificate_number(certificate_id):
    return int(certificate_id)


# =============================================================
# CLEAN & PROFESSIONAL GENERATE PDF (WITH LOGO)
# =============================================================

def generate_certificate_pdf(
    participant_name,
    training_name,
    certificate_no,
    issue_date,
    score=None,
):
    """
    Generates a clean, modern certificate PDF featuring the Tomer Softwares logo.
    """

    # A4 landscape
    page_width = 841.89
    page_height = 595.28

    output = BytesIO()

    pdf = canvas.Canvas(
        output,
        pagesize=(page_width, page_height)
    )

    cert_display_no = f"TS-TRN-{date.today().year}-{int(certificate_no):06d}"

    # ---------------------------------------------------------
    # ELEGANT BORDERS
    # ---------------------------------------------------------

    # Outer Border (Dark Navy Blue)
    pdf.setStrokeColor(HexColor("#0A2540"))
    pdf.setLineWidth(4)
    pdf.rect(30, 30, page_width - 60, page_height - 60)

    # Inner Border (Accent Blue)
    pdf.setStrokeColor(HexColor("#0056B3"))
    pdf.setLineWidth(1)
    pdf.rect(36, 36, page_width - 72, page_height - 72)

    # ---------------------------------------------------------
    # COMPANY LOGO & HEADER
    # ---------------------------------------------------------

    # Draw Logo at top-left inside border if exists
    if LOGO_PATH.exists():
        pdf.drawImage(
            ImageReader(str(LOGO_PATH)),
            60,
            page_height - 135,
            width=85,
            height=85,
            preserveAspectRatio=True,
            mask="auto"
        )

    # Main Company Title
    pdf.setFillColor(HexColor("#0A2540"))
    pdf.setFont("Helvetica-Bold", 30)
    pdf.drawString(160, page_height - 95, "TOMER SOFTWARES")

    pdf.setFillColor(HexColor("#0056B3"))
    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawString(162, page_height - 118, "CERTIFICATE OF TRAINING COMPLETION")

    # Decorative Line
    pdf.setStrokeColor(HexColor("#0056B3"))
    pdf.setLineWidth(1.5)
    pdf.line(162, page_height - 130, page_width - 60, page_height - 130)

    # ---------------------------------------------------------
    # RECIPIENT SECTION
    # ---------------------------------------------------------

    pdf.setFillColor(HexColor("#555555"))
    pdf.setFont("Helvetica", 14)
    pdf.drawCentredString(page_width / 2, page_height - 185, "This is proudly presented to")

    # Participant Name
    participant_name = str(participant_name).strip()
    pdf.setFillColor(HexColor("#0A2540"))
    pdf.setFont("Helvetica-Bold", 28)
    pdf.drawCentredString(page_width / 2, page_height - 230, participant_name)

    # Underline for name
    pdf.setStrokeColor(HexColor("#CCCCCC"))
    pdf.setLineWidth(0.8)
    pdf.line(page_width / 2 - 180, page_height - 240, page_width / 2 + 180, page_height - 240)

    # ---------------------------------------------------------
    # TRAINING DETAILS
    # ---------------------------------------------------------

    pdf.setFillColor(HexColor("#555555"))
    pdf.setFont("Helvetica", 14)
    pdf.drawCentredString(page_width / 2, page_height - 280, "for successfully completing the training program on")

    # Training Program Title
    training_name = str(training_name).strip()
    pdf.setFillColor(HexColor("#0056B3"))
    pdf.setFont("Helvetica-Bold", 22)
    pdf.drawCentredString(page_width / 2, page_height - 320, f'"{training_name}"')

    # Optional Score Display
    if score is not None and str(score).strip() != "":
        pdf.setFillColor(HexColor("#333333"))
        pdf.setFont("Helvetica-Bold", 12)
        pdf.drawCentredString(page_width / 2, page_height - 355, f"Grade / Score Secured: {score}")

    # ---------------------------------------------------------
    # FOOTER: CEO SIGNATURE & QR CODE
    # ---------------------------------------------------------

    # 1. Signature (Left Bottom)
    signature_font = get_signature_font()
    pdf.setFillColor(HexColor("#0A2540"))
    pdf.setFont(signature_font, 20)
    pdf.drawString(100, 110, "Rahul Tomer")

    pdf.setStrokeColor(HexColor("#0A2540"))
    pdf.setLineWidth(1)
    pdf.line(80, 100, 240, 100)

    pdf.setFillColor(HexColor("#555555"))
    pdf.setFont("Helvetica-Bold", 11)
    pdf.drawString(135, 83, "CEO")
    pdf.setFont("Helvetica", 9)
    pdf.drawString(100, 68, "Tomer Softwares")

    # 2. Dynamic QR Code (Right Bottom)
    qr_text = (
        f"TOMER SOFTWARES\n"
        f"Certificate No: {cert_display_no}\n"
        f"Participant: {participant_name}\n"
        f"Training: {training_name}\n"
        f"Issue Date: {issue_date}"
    )

    qr = qrcode.QRCode(version=1, box_size=4, border=1)
    qr.add_data(qr_text)
    qr.make(fit=True)

    qr_image = qr.make_image(fill_color="black", back_color="white")
    qr_buffer = BytesIO()
    qr_image.save(qr_buffer, format="PNG")
    qr_buffer.seek(0)

    pdf.drawImage(
        ImageReader(qr_buffer),
        page_width - 170,
        75,
        width=75,
        height=75,
        preserveAspectRatio=True
    )

    # Certificate Details Line (Bottom Center)
    pdf.setFillColor(HexColor("#777777"))
    pdf.setFont("Helvetica", 9)
    pdf.drawCentredString(
        page_width / 2,
        50,
        f"Certificate No: {cert_display_no}   |   Issue Date: {issue_date}"
    )

    pdf.showPage()
    pdf.save()

    output.seek(0)
    return output.getvalue()


# =============================================================
# DATABASE HELPERS
# =============================================================

def get_completed_trainings(db_connection):
    cursor = None

    try:
        cursor = db_connection.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT
                et.enrollment_id,
                et.employee_id,
                et.training_id,
                et.enrollment_date,
                et.completion_status,
                et.score,
                et.certificate_status AS enrollment_certificate_status,
                et.completed_date,
                et.remarks,

                CONCAT(
                    e.first_name,
                    ' ',
                    e.last_name
                ) AS participant_name,

                tp.training_name,
                tp.training_type,
                tp.trainer_name,
                tp.duration_days,
                tp.start_date,
                tp.end_date,
                tp.location,
                tp.status AS program_status,

                tc.certificate_id,
                tc.certificate_no,
                tc.issue_date,
                tc.certificate_status AS certificate_record_status,
                tc.issued_by

            FROM employee_training et

            INNER JOIN employee e
                ON et.employee_id = e.employee_id

            INNER JOIN training_program tp
                ON et.training_id = tp.training_id

            LEFT JOIN training_certificate tc
                ON tc.enrollment_id = et.enrollment_id
                AND tc.certificate_status = 'Issued'

            WHERE et.completion_status = 'Completed'

            ORDER BY
                et.completed_date DESC,
                et.enrollment_id DESC
            """
        )

        return cursor.fetchall()

    finally:
        if cursor is not None:
            cursor.close()


def create_or_get_certificate(db_connection, record):
    cursor = None

    try:
        cursor = db_connection.cursor(dictionary=True)

        enrollment_id = int(record["enrollment_id"])
        employee_id = int(record["employee_id"])
        training_id = int(record["training_id"])

        cursor.execute(
            """
            SELECT
                certificate_id,
                certificate_no,
                issue_date,
                certificate_status,
                issued_by
            FROM training_certificate
            WHERE enrollment_id = %s
            AND certificate_status = 'Issued'
            LIMIT 1
            """,
            (enrollment_id,)
        )

        existing = cursor.fetchone()

        if existing:
            return existing

        cursor.execute(
            """
            INSERT INTO training_certificate
            (
                enrollment_id,
                employee_id,
                training_id,
                certificate_no,
                issue_date,
                certificate_status,
                issued_by,
                remarks
            )
            VALUES
            (
                %s,
                %s,
                %s,
                NULL,
                %s,
                'Issued',
                %s,
                %s
            )
            """,
            (
                enrollment_id,
                employee_id,
                training_id,
                date.today(),
                "Rahul Tomer",
                "Training successfully completed."
            )
        )

        certificate_id = int(cursor.lastrowid)
        certificate_no = create_certificate_number(certificate_id)

        cursor.execute(
            """
            UPDATE training_certificate
            SET certificate_no = %s
            WHERE certificate_id = %s
            """,
            (
                certificate_no,
                certificate_id
            )
        )

        db_connection.commit()

        return {
            "certificate_id": certificate_id,
            "certificate_no": certificate_no,
            "issue_date": date.today(),
            "certificate_status": "Issued",
            "issued_by": "Rahul Tomer"
        }

    except Exception:
        db_connection.rollback()
        raise

    finally:
        if cursor is not None:
            cursor.close()


# =============================================================
# CERTIFICATES MODULE
# =============================================================

def show_certificates_module(db_connection):

    st.markdown("## 🏆 Training Certificates")
    st.caption("Completed employee trainings and downloadable certificates")
    st.markdown("---")

    try:
        completed_records = get_completed_trainings(db_connection)
    except mysql.connector.Error as err:
        st.error(f"❌ Database Error: {err}")
        return
    except Exception as err:
        st.error(f"❌ Error loading certificates: {err}")
        return

    if not completed_records:
        st.info("🎓 No completed training is available yet.")
        return

    search = st.text_input(
        "🔍 Search Completed Training",
        placeholder="Search by participant name, employee ID, training name or certificate number...",
        key="certificate_search"
    )

    filtered_records = completed_records

    if search:
        search_lower = search.strip().lower()
        filtered_records = [
            record for record in completed_records
            if (
                search_lower in str(record.get("participant_name", "")).lower()
                or search_lower in str(record.get("employee_id", "")).lower()
                or search_lower in str(record.get("training_name", "")).lower()
                or search_lower in str(record.get("certificate_no", "")).lower()
            )
        ]

    st.subheader(f"🎓 Completed Training ({len(filtered_records)})")

    for record in filtered_records:
        participant_name = record["participant_name"]
        training_name = record["training_name"]
        enrollment_id = int(record["enrollment_id"])

        with st.container(border=True):
            col1, col2, col3, col4 = st.columns([2.0, 3.0, 1.4, 1.6])

            with col1:
                st.markdown(f"**👤 {participant_name}**")
                st.caption(f"Employee ID: {record['employee_id']}")

            with col2:
                st.markdown(f"**🎓 {training_name}**")
                st.caption(f"Type: {record['training_type']}  •  Completed: {record['completed_date']}")

            with col3:
                if record["score"] is not None:
                    st.metric("Score", f"{record['score']}")
                else:
                    st.metric("Score", "N/A")

            with col4:
                if record["certificate_no"]:
                    st.success("Certificate Issued")
                else:
                    st.info("Ready to Generate")

                pdf_key = f"pdf_data_{enrollment_id}"

                if st.button("📄 Generate Certificate", key=f"cert_gen_{enrollment_id}", use_container_width=True):
                    try:
                        certificate = create_or_get_certificate(db_connection, record)
                        pdf_bytes = generate_certificate_pdf(
                            participant_name=participant_name,
                            training_name=training_name,
                            certificate_no=certificate["certificate_no"],
                            issue_date=certificate["issue_date"],
                            score=record["score"]
                        )
                        st.session_state[pdf_key] = pdf_bytes
                        st.rerun()
                    except Exception as err:
                        st.error(f"❌ Error: {err}")

                if pdf_key in st.session_state:
                    st.download_button(
                        label="⬇️ Download Certificate PDF",
                        data=st.session_state[pdf_key],
                        file_name=f"Training_Certificate_{participant_name.replace(' ', '_')}.pdf",
                        mime="application/pdf",
                        key=f"download_pdf_{enrollment_id}",
                        use_container_width=True
                    )