import streamlit as st
import pandas as pd
from datetime import date
from decimal import Decimal
from database import get_connection
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image   # <-- Added Image
import os


def calculate_net_salary(basic_salary, hra, da, bonus, deduction):
    basic = Decimal(str(basic_salary or 0))
    hra = Decimal(str(hra or 0))
    da = Decimal(str(da or 0))
    bonus = Decimal(str(bonus or 0))
    deduction = Decimal(str(deduction or 0))
    return (basic + hra + da + bonus - deduction).quantize(Decimal("0.01"))


def show_payroll_module():
    st.markdown('<div class="page-title">💰 Payroll Management</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">Employee Payroll & Salary Management</div>', unsafe_allow_html=True)

    if "payroll_action" not in st.session_state:
        st.session_state.payroll_action = None

    generate_col, update_col, delete_col, records_col, salary_col, refresh_col = st.columns(6)

    with generate_col:
        if st.button("➕ Generate Payroll", key="payroll_generate_button", use_container_width=True):
            st.session_state.payroll_action = "generate"
            st.rerun()

    with update_col:
        if st.button("✏️ Update Payroll", key="payroll_update_button", use_container_width=True):
            st.session_state.payroll_action = "update"
            st.rerun()

    with delete_col:
        if st.button("❌ Delete Payroll", key="payroll_delete_button", use_container_width=True):
            st.session_state.payroll_action = "delete"
            st.rerun()

    with records_col:
        if st.button("📋 Payroll Records", key="payroll_records_button", use_container_width=True):
            st.session_state.payroll_action = "records"
            st.rerun()

    with salary_col:
        if st.button("🧾 Salary Slip", key="payroll_salary_slip_button", use_container_width=True):
            st.session_state.payroll_action = "salary_slip"
            st.rerun()

    with refresh_col:
        if st.button("🔄 Refresh", key="payroll_refresh_button", use_container_width=True):
            st.session_state.payroll_action = None
            st.rerun()

    st.divider()

    if st.session_state.payroll_action == "generate":
        show_generate_payroll()
    elif st.session_state.payroll_action == "update":
        show_update_payroll()
    elif st.session_state.payroll_action == "delete":
        show_delete_payroll()
    elif st.session_state.payroll_action == "records":
        show_payroll_records()
    elif st.session_state.payroll_action == "salary_slip":
        show_salary_slip()
    else:
        st.info("Select an option above to manage payroll.")


def get_active_employees():
    connection = None
    cursor = None
    try:
        connection = get_connection()
        if connection is None:
            return []
        cursor = connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT employee_id, employee_code, first_name, last_name, status
            FROM employee
            WHERE LOWER(TRIM(status)) = 'active'
            ORDER BY employee_id
        """)
        return cursor.fetchall()
    except Exception as e:
        st.error(f"❌ Unable to load employees: {e}")
        return []
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


def show_generate_payroll():
    st.subheader("➕ Generate Payroll")
    employees = get_active_employees()

    if not employees:
        st.warning("⚠️ No active employees available.")
        return

    employee_options = {}
    for employee in employees:
        first_name = employee.get("first_name") or ""
        last_name = employee.get("last_name") or ""
        employee_code = employee.get("employee_code") or "N/A"
        label = f'{employee["employee_id"]} - {employee_code} - {first_name} {last_name}'.strip()
        employee_options[label] = employee["employee_id"]

    col1, col2 = st.columns(2)
    with col1:
        selected_employee = st.selectbox("Select Employee *", list(employee_options.keys()), key="generate_employee")
        selected_employee_id = employee_options[selected_employee]
    with col2:
        pay_month = st.selectbox("Pay Month *", range(1, 13), index=date.today().month - 1, key="generate_month")
        pay_year = st.number_input("Pay Year *", min_value=2000, max_value=2100, value=date.today().year, step=1, key="generate_year")

    st.divider()

    col3, col4 = st.columns(2)
    with col3:
        basic_salary = st.number_input("Basic Salary *", min_value=0.0, value=0.0, step=1000.0, format="%.2f", key="generate_basic")
    with col4:
        hra = st.number_input("HRA", min_value=0.0, value=0.0, step=500.0, format="%.2f", key="generate_hra")

    col5, col6 = st.columns(2)
    with col5:
        da = st.number_input("DA", min_value=0.0, value=0.0, step=500.0, format="%.2f", key="generate_da")
    with col6:
        bonus = st.number_input("Bonus", min_value=0.0, value=0.0, step=500.0, format="%.2f", key="generate_bonus")

    deduction = st.number_input("Deduction", min_value=0.0, value=0.0, step=500.0, format="%.2f", key="generate_deduction")

    net_salary = calculate_net_salary(basic_salary, hra, da, bonus, deduction)

    st.markdown("### 💰 NET SALARY")
    st.metric("Calculated Net Salary", f"₹{net_salary:,.2f}")
    st.caption("Basic + HRA + DA + Bonus − Deduction")

    col7, col8 = st.columns(2)
    with col7:
        payment_date = st.date_input("Payment Date", value=date.today(), key="generate_payment_date")
    with col8:
        payment_status = st.selectbox("Payment Status *", ["pending", "paid"], key="generate_status")

    st.divider()

    if not st.button("💾 Generate Payroll", key="generate_payroll_submit", use_container_width=True):
        return

    if basic_salary <= 0:
        st.error("❌ Basic salary must be greater than 0.")
        return

    if hra < 0 or da < 0 or bonus < 0 or deduction < 0:
        st.error("❌ Salary components cannot be negative.")
        return

    if bonus > basic_salary:
        st.error("❌ Bonus cannot be greater than basic salary.")
        return

    if payment_date > date.today():
        st.error("❌ Payment date cannot be a future date.")
        return

    if net_salary < 0:
        st.error("❌ Net salary cannot be negative.")
        return

    connection = None
    cursor = None
    try:
        connection = get_connection()
        if connection is None:
            st.error("❌ Unable to connect to MySQL database.")
            return

        cursor = connection.cursor()

        cursor.execute("""
            SELECT payroll_id
            FROM payroll
            WHERE employee_id = %s AND pay_month = %s AND pay_year = %s
            LIMIT 1
        """, (int(selected_employee_id), int(pay_month), int(pay_year)))

        if cursor.fetchone():
            st.error("❌ Payroll already exists for this employee for the selected month and year.")
            return

        final_net_salary = calculate_net_salary(basic_salary, hra, da, bonus, deduction)

        cursor.execute("""
            INSERT INTO payroll
            (employee_id, pay_month, pay_year, basic_salary, hra, da, bonus,
             deduction, net_salary, payment_date, payment_status)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            int(selected_employee_id), int(pay_month), int(pay_year),
            Decimal(str(basic_salary)), Decimal(str(hra)), Decimal(str(da)),
            Decimal(str(bonus)), Decimal(str(deduction)), final_net_salary,
            payment_date, payment_status
        ))

        payroll_id = cursor.lastrowid
        connection.commit()

        st.success("✅ Payroll generated successfully!")
        st.success(f"Payroll ID: {payroll_id} | Net Salary: ₹{final_net_salary:,.2f}")
        st.session_state.payroll_action = "records"
        st.rerun()

    except Exception as e:
        if connection:
            try:
                connection.rollback()
            except Exception:
                pass
        st.error(f"❌ Unable to generate payroll: {e}")
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


def show_update_payroll():
    st.subheader("✏️ Update Payroll")
    connection = None
    cursor = None

    try:
        connection = get_connection()
        if connection is None:
            st.error("❌ Unable to connect to MySQL database.")
            return

        cursor = connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT p.payroll_id, p.employee_id, p.pay_month, p.pay_year,
                   p.basic_salary, p.hra, p.da, p.bonus, p.deduction,
                   p.net_salary, p.payment_date, p.payment_status,
                   e.employee_code, e.first_name, e.last_name
            FROM payroll p
            LEFT JOIN employee e ON p.employee_id = e.employee_id
            ORDER BY p.pay_year DESC, p.pay_month DESC, p.payroll_id DESC
        """)
        records = cursor.fetchall()

        if not records:
            st.info("📭 No payroll records available.")
            return

        options = {}
        for record in records:
            name = f'{record.get("first_name") or ""} {record.get("last_name") or ""}'.strip()
            label = (
                f'Payroll #{record["payroll_id"]} | {record.get("employee_code") or "N/A"} | '
                f'{name} | {record["pay_month"]}/{record["pay_year"]} | '
                f'{str(record["payment_status"]).upper()}'
            )
            options[label] = record

        selected_label = st.selectbox("Select Payroll Record *", list(options.keys()), key="update_payroll_selection")
        record = options[selected_label]

        if str(record["payment_status"]).strip().lower() == "paid":
            st.error("🔒 Paid payroll cannot be updated.")
            return

        col1, col2 = st.columns(2)
        with col1:
            basic_salary = st.number_input(
                "Basic Salary *", min_value=0.0, value=float(record["basic_salary"] or 0),
                step=1000.0, format="%.2f", key=f'update_basic_{record["payroll_id"]}'
            )
        with col2:
            hra = st.number_input(
                "HRA", min_value=0.0, value=float(record["hra"] or 0),
                step=500.0, format="%.2f", key=f'update_hra_{record["payroll_id"]}'
            )

        col3, col4 = st.columns(2)
        with col3:
            da = st.number_input(
                "DA", min_value=0.0, value=float(record["da"] or 0),
                step=500.0, format="%.2f", key=f'update_da_{record["payroll_id"]}'
            )
        with col4:
            bonus = st.number_input(
                "Bonus", min_value=0.0, value=float(record["bonus"] or 0),
                step=500.0, format="%.2f", key=f'update_bonus_{record["payroll_id"]}'
            )

        deduction = st.number_input(
            "Deduction", min_value=0.0, value=float(record["deduction"] or 0),
            step=500.0, format="%.2f", key=f'update_deduction_{record["payroll_id"]}'
        )

        net_salary = calculate_net_salary(basic_salary, hra, da, bonus, deduction)
        st.markdown("### 💰 NET SALARY")
        st.metric("Calculated Net Salary", f"₹{net_salary:,.2f}")
        st.caption("Basic + HRA + DA + Bonus − Deduction")

        col5, col6 = st.columns(2)
        with col5:
            payment_date = st.date_input(
                "Payment Date",
                value=record["payment_date"] or date.today(),
                key=f'update_date_{record["payroll_id"]}'
            )
        with col6:
            current_status = str(record["payment_status"]).strip().lower()
            payment_status = st.selectbox(
                "Payment Status", ["pending", "paid"],
                index=0 if current_status == "pending" else 1,
                key=f'update_status_{record["payroll_id"]}'
            )

        st.divider()

        if not st.button("💾 Update Payroll", key=f'update_submit_{record["payroll_id"]}', use_container_width=True):
            return

        if basic_salary <= 0:
            st.error("❌ Basic salary must be greater than 0.")
            return
        if hra < 0 or da < 0 or bonus < 0 or deduction < 0:
            st.error("❌ Salary components cannot be negative.")
            return
        if bonus > basic_salary:
            st.error("❌ Bonus cannot be greater than basic salary.")
            return
        if payment_date > date.today():
            st.error("❌ Payment date cannot be future date.")
            return
        if net_salary < 0:
            st.error("❌ Net salary cannot be negative.")
            return

        cursor.execute("""
            UPDATE payroll
            SET basic_salary=%s, hra=%s, da=%s, bonus=%s, deduction=%s,
                net_salary=%s, payment_date=%s, payment_status=%s
            WHERE payroll_id=%s
        """, (
            Decimal(str(basic_salary)), Decimal(str(hra)), Decimal(str(da)),
            Decimal(str(bonus)), Decimal(str(deduction)), net_salary,
            payment_date, payment_status, record["payroll_id"]
        ))

        connection.commit()
        st.success(f'✅ Payroll #{record["payroll_id"]} updated successfully.')
        st.success(f"💰 New Net Salary: ₹{net_salary:,.2f}")
        st.session_state.payroll_action = "records"
        st.rerun()

    except Exception as e:
        if connection:
            try:
                connection.rollback()
            except Exception:
                pass
        st.error(f"❌ Unable to update payroll: {e}")
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


def show_delete_payroll():
    st.subheader("❌ Delete Payroll")
    connection = None
    cursor = None

    try:
        connection = get_connection()
        if connection is None:
            st.error("❌ Unable to connect to MySQL database.")
            return

        cursor = connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT p.payroll_id, p.employee_id, p.pay_month, p.pay_year,
                   p.net_salary, p.payment_status,
                   e.employee_code, e.first_name, e.last_name
            FROM payroll p
            LEFT JOIN employee e ON p.employee_id = e.employee_id
            ORDER BY p.pay_year DESC, p.pay_month DESC, p.payroll_id DESC
        """)
        records = cursor.fetchall()

        if not records:
            st.info("📭 No payroll records available for deletion.")
            return

        payroll_options = {}
        for record in records:
            employee_name = f'{record["first_name"] or ""} {record["last_name"] or ""}'.strip()
            status = str(record["payment_status"] or "").strip().lower()
            label = (
                f'Payroll #{record["payroll_id"]} | {record["employee_code"] or "N/A"} | '
                f'{employee_name} | {record["pay_month"]}/{record["pay_year"]} | '
                f'₹{float(record["net_salary"] or 0):,.2f} | {status.upper()}'
            )
            payroll_options[label] = record

        selected_label = st.selectbox("Select Payroll Record *", list(payroll_options.keys()), key="delete_payroll_selection")
        selected_record = payroll_options[selected_label]

        st.markdown("### 📋 Payroll Details")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Payroll ID", selected_record["payroll_id"])
        with col2:
            st.metric("Employee", selected_record["employee_code"] or "N/A")
        with col3:
            st.metric("Net Salary", f'₹{float(selected_record["net_salary"] or 0):,.2f}')

        status = str(selected_record["payment_status"] or "").strip().lower()
        if status == "paid":
            st.error("🔒 PAID payroll cannot be deleted.")
            st.info("Paid payroll records are protected for payroll history.")
            return

        if status == "pending":
            st.warning("🟠 This payroll is currently PENDING.")

        st.divider()
        st.warning("⚠️ Delete करने के बाद यह payroll record permanently database से remove हो जाएगा.")

        confirm_delete = st.checkbox(
            "I understand that this payroll will be permanently deleted.",
            key=f'delete_confirm_{selected_record["payroll_id"]}'
        )

        if not st.button("🗑️ Delete Payroll", key=f'delete_submit_{selected_record["payroll_id"]}', use_container_width=True):
            return

        if not confirm_delete:
            st.error("❌ Please confirm deletion first.")
            return

        cursor.execute("""
            SELECT payroll_id, payment_status
            FROM payroll
            WHERE payroll_id = %s
        """, (selected_record["payroll_id"],))
        current_record = cursor.fetchone()

        if not current_record:
            st.error("❌ Payroll record no longer exists.")
            return

        current_status = str(current_record["payment_status"] or "").strip().lower()
        if current_status == "paid":
            st.error("🔒 This payroll is PAID and cannot be deleted.")
            return

        cursor.execute("DELETE FROM payroll WHERE payroll_id = %s", (selected_record["payroll_id"],))

        if cursor.rowcount != 1:
            connection.rollback()
            st.error("❌ Payroll was not deleted.")
            return

        connection.commit()
        st.success(f'✅ Payroll #{selected_record["payroll_id"]} deleted successfully.')
        st.session_state.payroll_action = "records"
        st.rerun()

    except Exception as e:
        if connection:
            try:
                connection.rollback()
            except Exception:
                pass
        st.error(f"❌ Unable to delete payroll: {e}")
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()




def create_salary_slip_pdf(record):
    pdf_buffer = BytesIO()

    document = SimpleDocTemplate(
        pdf_buffer, pagesize=A4,
        rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40
    )

    styles = getSampleStyleSheet()
    title_style = styles["Title"]
    title_style.alignment = TA_CENTER

    employee_code = record["employee_code"] or "N/A"
    employee_name = f'{record["first_name"] or ""} {record["last_name"] or ""}'.strip()
    pay_month = record["pay_month"]
    pay_year = record["pay_year"]
    payment_date = record["payment_date"]
    payment_status = str(record["payment_status"] or "pending").upper()

    basic_salary = float(record["basic_salary"] or 0)
    hra = float(record["hra"] or 0)
    da = float(record["da"] or 0)
    bonus = float(record["bonus"] or 0)
    deduction = float(record["deduction"] or 0)
    net_salary = float(record["net_salary"] or (basic_salary + hra + da + bonus - deduction))

    story = []

    # ----- INSERT LOGO (with safe path) -----
    # Try to locate the image in the same folder as this script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    logo_path = os.path.join(script_dir, "Gemini_Generated_Image_e1s6z9e1s6z9e1s6.png")

    try:
        if os.path.exists(logo_path):
            logo = Image(logo_path, width=120, height=60, hAlign='CENTER')
            story.append(logo)
            story.append(Spacer(1, 10))
        else:
            # If file is missing, we simply skip the logo (no error)
            pass
    except Exception:
        # In case of any other error, skip logo
        pass
    # ---------------------------------------

    story.append(Paragraph("TOMER SOFTWARES", title_style))
    story.append(Paragraph("ENTERPRISE HRMS", styles["Heading2"]))
    story.append(Paragraph("SALARY SLIP", styles["Heading2"]))
    story.append(Spacer(1, 15))

    employee_data = [
        ["Employee Code", employee_code],
        ["Employee Name", employee_name],
        ["Pay Month", str(pay_month)],
        ["Pay Year", str(pay_year)],
        ["Payment Date", str(payment_date)],
        ["Payment Status", payment_status],
    ]

    employee_table = Table(employee_data, colWidths=[150, 300])
    employee_table.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("BACKGROUND", (0, 0), (0, -1), colors.lightgrey),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("PADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(employee_table)
    story.append(Spacer(1, 20))

    salary_data = [
        ["Salary Component", "Amount"],
        ["Basic Salary", f"Rs. {basic_salary:,.2f}"],
        ["HRA", f"Rs. {hra:,.2f}"],
        ["DA", f"Rs. {da:,.2f}"],
        ["Bonus", f"Rs. {bonus:,.2f}"],
        ["Deduction", f"Rs. {deduction:,.2f}"],
        ["NET SALARY", f"Rs. {net_salary:,.2f}"],
    ]

    salary_table = Table(salary_data, colWidths=[300, 150])
    salary_table.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, -1), (-1, -1), 13),
        ("ALIGN", (1, 1), (1, -1), "RIGHT"),
        ("PADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(salary_table)
    story.append(Spacer(1, 25))
    story.append(Paragraph("This is a computer generated salary slip.", styles["Normal"]))

    document.build(story)
    pdf_data = pdf_buffer.getvalue()
    pdf_buffer.close()
    return pdf_data

def show_salary_slip():
    st.subheader("🧾 Salary Slip")
    connection = None
    cursor = None

    try:
        connection = get_connection()
        if connection is None:
            st.error("❌ Unable to connect to MySQL database.")
            return

        cursor = connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT p.payroll_id, p.employee_id, p.pay_month, p.pay_year,
                   p.basic_salary, p.hra, p.da, p.bonus, p.deduction,
                   p.net_salary, p.payment_date, p.payment_status,
                   p.salary_slip_pdf,
                   e.employee_code, e.first_name, e.last_name
            FROM payroll p
            LEFT JOIN employee e ON p.employee_id = e.employee_id
            ORDER BY p.pay_year DESC, p.pay_month DESC, p.payroll_id DESC
        """)
        records = cursor.fetchall()

        if not records:
            st.info("📭 No payroll records available for salary slip.")
            return

        payroll_options = {}
        for record in records:
            employee_name = f'{record["first_name"] or ""} {record["last_name"] or ""}'.strip()
            label = (
                f'Payroll #{record["payroll_id"]} | {record["employee_code"] or "N/A"} | '
                f'{employee_name} | {record["pay_month"]}/{record["pay_year"]}'
            )
            payroll_options[label] = record

        selected_label = st.selectbox(
            "Select Payroll Record *",
            list(payroll_options.keys()),
            key="salary_slip_selection"
        )
        selected_record = payroll_options[selected_label]

        payroll_id = selected_record["payroll_id"]
        employee_code = selected_record["employee_code"] or "N/A"
        employee_name = f'{selected_record["first_name"] or ""} {selected_record["last_name"] or ""}'.strip()
        pay_month = selected_record["pay_month"]
        pay_year = selected_record["pay_year"]

        basic_salary = float(selected_record["basic_salary"] or 0)
        hra = float(selected_record["hra"] or 0)
        da = float(selected_record["da"] or 0)
        bonus = float(selected_record["bonus"] or 0)
        deduction = float(selected_record["deduction"] or 0)
        net_salary = float(selected_record["net_salary"] or (basic_salary + hra + da + bonus - deduction))
        payment_status = str(selected_record["payment_status"] or "pending").upper()
        payment_date = selected_record["payment_date"]

        st.divider()
        st.markdown("### 📄 Salary Slip Preview")

        st.markdown(f"""
        <div style="border:1px solid #d1d5db;border-radius:12px;padding:25px;background:#ffffff;">
            <div style="text-align:center;font-size:24px;font-weight:800;">TOMER SOFTWARES</div>
            <div style="text-align:center;font-size:18px;font-weight:700;margin-top:5px;">SALARY SLIP</div>
            <hr>
            <b>Employee Code:</b> {employee_code}<br>
            <b>Employee Name:</b> {employee_name}<br>
            <b>Pay Period:</b> {pay_month}/{pay_year}<br>
            <b>Payment Date:</b> {payment_date}<br>
            <b>Payment Status:</b> {payment_status}
            <hr>
            <b>Basic Salary:</b> ₹{basic_salary:,.2f}<br>
            <b>HRA:</b> ₹{hra:,.2f}<br>
            <b>DA:</b> ₹{da:,.2f}<br>
            <b>Bonus:</b> ₹{bonus:,.2f}<br>
            <b>Deduction:</b> ₹{deduction:,.2f}
            <hr>
            <div style="font-size:22px;font-weight:800;">NET SALARY: ₹{net_salary:,.2f}</div>
        </div>
        """, unsafe_allow_html=True)

        st.divider()

        if st.button("📄 Generate Salary Slip PDF", key=f"generate_salary_pdf_{payroll_id}", use_container_width=True):
            pdf_data = create_salary_slip_pdf(selected_record)

            cursor.execute("""
                UPDATE payroll
                SET salary_slip_pdf = %s
                WHERE payroll_id = %s
            """, (pdf_data, payroll_id))
            connection.commit()

            st.success("✅ Salary Slip PDF generated and saved successfully in database.")

            st.download_button(
                label="📥 Download Salary Slip",
                data=pdf_data,
                file_name=f"Salary_Slip_{employee_code}_{pay_month}_{pay_year}.pdf",
                mime="application/pdf",
                key=f"download_salary_pdf_{payroll_id}",
                use_container_width=True
            )

        elif selected_record["salary_slip_pdf"]:
            st.success("✅ Salary Slip PDF already exists in database.")

            st.download_button(
                label="📥 Download Existing Salary Slip",
                data=selected_record["salary_slip_pdf"],
                file_name=f"Salary_Slip_{employee_code}_{pay_month}_{pay_year}.pdf",
                mime="application/pdf",
                key=f"existing_salary_pdf_{payroll_id}",
                use_container_width=True
            )

    except Exception as e:
        if connection:
            try:
                connection.rollback()
            except Exception:
                pass
        st.error(f"❌ Unable to generate salary slip: {e}")
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


def repair_null_net_salaries(connection):
    cursor = None
    try:
        cursor = connection.cursor()
        cursor.execute("""
            UPDATE payroll
            SET net_salary =
                COALESCE(basic_salary, 0) +
                COALESCE(hra, 0) +
                COALESCE(da, 0) +
                COALESCE(bonus, 0) -
                COALESCE(deduction, 0)
            WHERE net_salary IS NULL
        """)
        connection.commit()
        return cursor.rowcount
    except Exception:
        try:
            connection.rollback()
        except Exception:
            pass
        return 0
    finally:
        if cursor:
            cursor.close()


def show_payroll_records():
    st.subheader("📋 Payroll Records")
    connection = None
    cursor = None

    try:
        connection = get_connection()
        if connection is None:
            st.error("❌ Unable to connect to database.")
            return

        repair_null_net_salaries(connection)
        cursor = connection.cursor(dictionary=True)

        filter1, filter2, filter3 = st.columns(3)

        with filter1:
            search_employee = st.text_input(
                "🔍 Search Employee",
                placeholder="ID / Code / Name",
                key="payroll_search_employee"
            )

        with filter2:
            selected_month = st.selectbox(
                "📅 Pay Month", [0] + list(range(1, 13)),
                format_func=lambda x: "All Months" if x == 0 else str(x),
                key="payroll_filter_month"
            )

        with filter3:
            selected_year = st.selectbox(
                "📆 Pay Year", [0, 2024, 2025, 2026],
                format_func=lambda x: "All Years" if x == 0 else str(x),
                key="payroll_filter_year"
            )

        query = """
            SELECT p.payroll_id, p.employee_id, e.employee_code,
                   CONCAT(COALESCE(e.first_name, ''), ' ', COALESCE(e.last_name, '')) AS employee_name,
                   p.pay_month, p.pay_year, p.basic_salary, p.hra, p.da,
                   p.bonus, p.deduction,
                   (COALESCE(p.basic_salary,0) + COALESCE(p.hra,0) +
                    COALESCE(p.da,0) + COALESCE(p.bonus,0) -
                    COALESCE(p.deduction,0)) AS calculated_net_salary,
                   p.net_salary, p.payment_date, p.payment_status, p.created_at
            FROM payroll p
            LEFT JOIN employee e ON p.employee_id = e.employee_id
            WHERE 1=1
        """
        params = []

        if search_employee.strip():
            query += """
                AND (
                    CAST(p.employee_id AS CHAR) LIKE %s
                    OR e.employee_code LIKE %s
                    OR CONCAT(COALESCE(e.first_name,''), ' ', COALESCE(e.last_name,'')) LIKE %s
                )
            """
            value = f"%{search_employee.strip()}%"
            params.extend([value, value, value])

        if selected_month != 0:
            query += " AND p.pay_month = %s"
            params.append(int(selected_month))

        if selected_year != 0:
            query += " AND p.pay_year = %s"
            params.append(int(selected_year))

        query += " ORDER BY p.pay_year DESC, p.pay_month DESC, p.payroll_id DESC"

        cursor.execute(query, tuple(params))
        records = cursor.fetchall()

        if not records:
            st.info("📭 No payroll records found.")
            return

        df = pd.DataFrame(records)

        numeric_columns = [
            "basic_salary", "hra", "da", "bonus", "deduction",
            "net_salary", "calculated_net_salary"
        ]

        for column in numeric_columns:
            df[column] = pd.to_numeric(df[column], errors="coerce").fillna(0)

        df["net_salary"] = df["calculated_net_salary"]

        total_basic = df["basic_salary"].sum()
        total_hra = df["hra"].sum()
        total_da = df["da"].sum()
        total_bonus = df["bonus"].sum()
        total_deduction = df["deduction"].sum()
        total_net = df["net_salary"].sum()

        st.markdown("### 💰 Payroll Summary")

        c1, c2, c3 = st.columns(3)
        with c1:
            st.metric("Basic Salary", f"₹{total_basic:,.2f}")
        with c2:
            st.metric("HRA", f"₹{total_hra:,.2f}")
        with c3:
            st.metric("DA", f"₹{total_da:,.2f}")

        c4, c5, c6 = st.columns(3)
        with c4:
            st.metric("Bonus", f"₹{total_bonus:,.2f}")
        with c5:
            st.metric("Deduction", f"₹{total_deduction:,.2f}")
        with c6:
            st.metric("Net Salary", f"₹{total_net:,.2f}")

        st.divider()

        pending_count = (
            df["payment_status"].astype(str).str.strip().str.lower().eq("pending").sum()
        )
        paid_count = (
            df["payment_status"].astype(str).str.strip().str.lower().eq("paid").sum()
        )

        status1, status2 = st.columns(2)
        with status1:
            st.warning(f"🟠 Pending Payroll: **{pending_count}**")
        with status2:
            st.success(f"🟢 Paid Payroll: **{paid_count}**")

        st.divider()

        display_df = df[[
            "payroll_id", "employee_id", "employee_code", "employee_name",
            "pay_month", "pay_year", "basic_salary", "hra", "da", "bonus",
            "deduction", "net_salary", "payment_date", "payment_status", "created_at"
        ]].copy()

        display_df.columns = [
            "Payroll ID", "Employee ID", "Employee Code", "Employee Name",
            "Month", "Year", "Basic Salary", "HRA", "DA", "Bonus",
            "Deduction", "Net Salary", "Payment Date", "Status", "Created At"
        ]

        display_df["Payment Date"] = pd.to_datetime(
            display_df["Payment Date"], errors="coerce"
        ).dt.strftime("%d-%m-%Y")

        display_df["Created At"] = pd.to_datetime(
            display_df["Created At"], errors="coerce"
        ).dt.strftime("%d-%m-%Y %H:%M")

        salary_columns = ["Basic Salary", "HRA", "DA", "Bonus", "Deduction", "Net Salary"]
        for column in salary_columns:
            display_df[column] = display_df[column].apply(
                lambda x: f"₹{float(x):,.2f}" if pd.notna(x) else "₹0.00"
            )

        display_df["Status"] = display_df["Status"].apply(
            lambda x:
                "🟠 PENDING" if str(x).strip().lower() == "pending"
                else "🟢 PAID" if str(x).strip().lower() == "paid"
                else f"🔴 {str(x).upper()}"
        )

        def style_status_row(row):
            status = str(row["Status"]).upper()
            if "PENDING" in status:
                return ["background-color:#fff3cd;color:#856404;font-weight:700;"] * len(row)
            if "PAID" in status:
                return ["background-color:#d1e7dd;color:#0f5132;font-weight:700;"] * len(row)
            return [""] * len(row)

        styled_df = display_df.style.apply(style_status_row, axis=1)

        st.dataframe(styled_df, use_container_width=True, hide_index=True)
        st.caption(f"Total Payroll Records: {len(display_df)}")

    except Exception as e:
        st.error(f"❌ Unable to load payroll records: {e}")
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()