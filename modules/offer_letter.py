import os
import streamlit as st
import mysql.connector
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

# =========================================================
# PDF GENERATOR FUNCTION
# =========================================================
def generate_offer_letter_pdf(candidate_name, job_title, salary, offer_date, joining_date):
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'CompanyHeader',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#1A365D")
    )
    
    subtitle_style = ParagraphStyle(
        'CompanySub',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#4A5568")
    )

    body_style = ParagraphStyle(
        'BodyDark',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=15,
        textColor=colors.HexColor("#2D3748")
    )

    bold_body_style = ParagraphStyle(
        'BodyDarkBold',
        parent=body_style,
        fontName='Helvetica-Bold'
    )

    story = []

    # 1. HEADER SECTION
    logo_path = "assets/logo.png"
    company_info = [
        Paragraph("<b>ENTERPRISE HRMS PVT. LTD.</b>", title_style),
        Paragraph("123 Business Tower, Tech Park, City, India", subtitle_style),
        Paragraph("Email: hr@enterprisehrms.com | Web: www.enterprisehrms.com", subtitle_style)
    ]

    if os.path.exists(logo_path):
        logo_img = Image(logo_path, width=80, height=80)
        header_table = Table([[logo_img, company_info]], colWidths=[90, 440])
    else:
        header_table = Table([[company_info]], colWidths=[530])

    header_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ALIGN', (0,0), (0,0), 'LEFT')
    ]))
    story.append(header_table)
    story.append(Spacer(1, 15))

    # Divider Line
    story.append(Table([['']], colWidths=[530], rowHeights=[2], style=TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#1A365D"))
    ])))
    story.append(Spacer(1, 20))

    # 2. DOCUMENT TITLE
    story.append(Paragraph("<b>LETTER OF OFFER</b>", ParagraphStyle('DocTitle', parent=title_style, fontSize=14, leading=18, alignment=1)))
    story.append(Spacer(1, 15))

    meta_data = [
        [Paragraph(f"<b>Date:</b> {offer_date}", body_style), Paragraph(f"<b>Ref No:</b> HR/OFFER/{str(offer_date).replace('-', '')}", body_style)]
    ]
    meta_table = Table(meta_data, colWidths=[265, 265])
    meta_table.setStyle(TableStyle([('ALIGN', (1,0), (1,0), 'RIGHT')]))
    story.append(meta_table)
    story.append(Spacer(1, 15))

    # 3. SALUTATION & INTRO
    story.append(Paragraph(f"<b>To,</b><br/><b>{candidate_name}</b>", body_style))
    story.append(Spacer(1, 10))

    intro_text = f"Dear <b>{candidate_name}</b>,<br/><br/>" \
                 f"We are pleased to offer you the position of <b>{job_title}</b> at <b>Enterprise HRMS Pvt. Ltd.</b> " \
                 f"We were greatly impressed by your credentials and experience during the evaluation process."
    story.append(Paragraph(intro_text, body_style))
    story.append(Spacer(1, 15))

    # 4. OFFER DETAILS TABLE
    details_data = [
        [Paragraph("<b>Designation</b>", bold_body_style), Paragraph(str(job_title), body_style)],
        [Paragraph("<b>Annual CTC / Salary</b>", bold_body_style), Paragraph(f"₹ {float(salary):,.2f}", body_style)],
        [Paragraph("<b>Expected Joining Date</b>", bold_body_style), Paragraph(str(joining_date), body_style)],
        [Paragraph("<b>Work Location</b>", bold_body_style), Paragraph("Headquarters / Remote", body_style)]
    ]

    details_table = Table(details_data, colWidths=[180, 350])
    details_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#F7FAFC")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#E2E8F0")),
        ('PADDING', (0,0), (-1,-1), 8),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE')
    ]))
    story.append(details_table)
    story.append(Spacer(1, 20))

    # 5. CLOSING & SIGNATURES
    terms_text = "Please review this offer carefully. Kindly sign and return a duplicate copy of this letter as a token of your acceptance within 3 working days."
    story.append(Paragraph(terms_text, body_style))
    story.append(Spacer(1, 40))

    sig_data = [
        [Paragraph("<b>For Enterprise HRMS Pvt. Ltd.</b>", bold_body_style), Paragraph("<b>Candidate Acceptance</b>", bold_body_style)],
        ["", ""],
        [Paragraph("Authorized Signatory", body_style), Paragraph(f"Signature: ________________<br/>Name: {candidate_name}", body_style)]
    ]
    sig_table = Table(sig_data, colWidths=[265, 265], rowHeights=[20, 35, 30])
    sig_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'BOTTOM')
    ]))
    story.append(sig_table)

    doc.build(story)
    buffer.seek(0)
    return buffer

# =========================================================
# MAIN STREAMLIT MODULE FUNCTION
# =========================================================
def show_offer_letter_module(db):
    st.markdown('<div class="page-title">Offer Letter Management</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">Manage, issue, track, and view offer history</div>', unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["📜 Create Offer Letter", "📊 Manage Offer Letters", "📜 Offer History"])

    # ---------------------------------------------------------
    # TAB 1: CREATE NEW OFFER LETTER
    # ---------------------------------------------------------
    with tab1:
        st.subheader("Issue New Offer Letter")

        cursor = db.cursor(dictionary=True)
        
        # Fetch 'Selected' candidates
        cursor.execute("SELECT candidate_id, CONCAT(first_name, ' ', last_name) AS full_name FROM candidate WHERE status = 'Selected'")
        candidates = cursor.fetchall()
        candidate_dict = {f"{c['full_name']} (ID: {c['candidate_id']})": (c['candidate_id'], c['full_name']) for c in candidates} if candidates else {}

        # Fetch 'Open' jobs
        cursor.execute("SELECT job_id, job_title FROM job_openings WHERE status = 'Open'")
        jobs = cursor.fetchall()
        job_dict = {f"{j['job_title']} (ID: {j['job_id']})": (j['job_id'], j['job_title']) for j in jobs} if jobs else {}
        
        cursor.close()

        if not candidate_dict:
            st.warning("⚠️ Koi Candidate 'Selected' status mein nahi hai. Offer letter generate karne ke liye pehle candidate status 'Selected' set karein.")
        elif not job_dict:
            st.warning("⚠️ Koi Job Opening 'Open' status mein nahi hai.")
        else:
            with st.form("create_offer_form", clear_on_submit=False):
                col1, col2 = st.columns(2)

                with col1:
                    selected_candidate_key = st.selectbox("Select Candidate", list(candidate_dict.keys()))
                    offer_date = st.date_input("Offer Date")
                    offered_salary = st.number_input("Offered Salary", min_value=1.0, step=5000.0)

                with col2:
                    selected_job_key = st.selectbox("Select Job Opening", list(job_dict.keys()))
                    joining_date = st.date_input("Expected Joining Date")
                    offer_status = st.selectbox("Offer Status", ["Draft", "Issued", "Accepted", "Rejected", "Expired"])

                action_by = st.text_input("Issued/Created By", value="HR")
                remarks = st.text_area("Remarks / Notes", placeholder="Enter additional notes or special terms...")

                submit_btn = st.form_submit_button("Generate Offer Letter")

                if submit_btn:
                    c_id, c_name = candidate_dict[selected_candidate_key]
                    j_id, j_title = job_dict[selected_job_key]

                    if joining_date < offer_date:
                        st.error("Joining Date, Offer Date se pehle nahi ho sakti.")
                    elif offered_salary <= 0:
                        st.error("Salary positive honi zaroori hai.")
                    else:
                        try:
                            cursor = db.cursor()
                            
                            insert_query = """
                                INSERT INTO offer_letter 
                                (candidate_id, job_id, offer_date, joining_date, offered_salary, offer_status, remarks)
                                VALUES (%s, %s, %s, %s, %s, %s, %s)
                            """
                            cursor.execute(insert_query, (c_id, j_id, offer_date, joining_date, offered_salary, offer_status, remarks))
                            db.commit()
                            cursor.close()

                            # Store PDF data in Session State
                            st.session_state['generated_pdf_data'] = generate_offer_letter_pdf(
                                candidate_name=c_name,
                                job_title=j_title,
                                salary=offered_salary,
                                offer_date=offer_date,
                                joining_date=joining_date
                            )
                            st.session_state['generated_pdf_name'] = f"Offer_Letter_{c_name.replace(' ', '_')}.pdf"
                            st.success("Offer Letter successfully created in database!")

                        except mysql.connector.Error as err:
                            st.error(f"Database Error: {err}")

            # FORM KE BAHAR RENDER KIYA GAYA DOWNLOAD BUTTON
            if 'generated_pdf_data' in st.session_state and st.session_state['generated_pdf_data']:
                st.download_button(
                    label="📥 Download Created Offer Letter (PDF)",
                    data=st.session_state['generated_pdf_data'],
                    file_name=st.session_state['generated_pdf_name'],
                    mime="application/pdf",
                    key="tab1_pdf_download"
                )

    # ---------------------------------------------------------
    # TAB 2: MANAGE & VIEW OFFER LETTERS
    # ---------------------------------------------------------
    with tab2:
        st.subheader("All Offer Letters")

        cursor = db.cursor(dictionary=True)
        fetch_query = """
            SELECT 
                o.offer_id,
                CONCAT(c.first_name, ' ', c.last_name) AS candidate_name,
                j.job_title,
                o.offer_date,
                o.joining_date,
                o.offered_salary,
                o.offer_status,
                o.remarks
            FROM offer_letter o
            JOIN candidate c ON o.candidate_id = c.candidate_id
            JOIN job_openings j ON o.job_id = j.job_id
            ORDER BY o.offer_id DESC
        """
        cursor.execute(fetch_query)
        offers = cursor.fetchall()
        cursor.close()

        if offers:
            st.dataframe(offers, use_container_width=True)
            
            st.markdown("---")
            st.subheader("📄 Download PDF for Existing Offer")
            
            offer_options = {f"Offer #{row['offer_id']} - {row['candidate_name']} ({row['job_title']})": row for row in offers}
            selected_offer_key = st.selectbox("Select Record to Download PDF", list(offer_options.keys()))
            
            if selected_offer_key:
                record = offer_options[selected_offer_key]
                pdf_file = generate_offer_letter_pdf(
                    candidate_name=record['candidate_name'],
                    job_title=record['job_title'],
                    salary=record['offered_salary'],
                    offer_date=record['offer_date'],
                    joining_date=record['joining_date']
                )
                st.download_button(
                    label=f"📥 Download PDF for {record['candidate_name']}",
                    data=pdf_file,
                    file_name=f"Offer_{record['offer_id']}_{record['candidate_name'].replace(' ', '_')}.pdf",
                    mime="application/pdf",
                    key="tab2_pdf_download"
                )
        else:
            st.info("Koi offer letter records nahi mile.")

    # ---------------------------------------------------------
    # TAB 3: OFFER LETTER HISTORY
    # ---------------------------------------------------------
    with tab3:
        st.subheader("Offer Status History Logs")

        cursor = db.cursor(dictionary=True)
        history_fetch_query = """
            SELECT 
                h.history_id,
                h.offer_id,
                CONCAT(c.first_name, ' ', c.last_name) AS candidate_name,
                h.action_type,
                h.old_status,
                h.new_status,
                h.action_by,
                h.action_time,
                h.remarks
            FROM offer_history h
            JOIN candidate c ON h.candidate_id = c.candidate_id
            ORDER BY h.history_id DESC
        """
        cursor.execute(history_fetch_query)
        history_logs = cursor.fetchall()
        cursor.close()

        if history_logs:
            st.dataframe(history_logs, use_container_width=True)
        else:
            st.info("Koi history logs nahi mile.")