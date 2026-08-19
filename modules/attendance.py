import streamlit as st
import pandas as pd

from datetime import date, datetime, time, timedelta

from database import get_connection


# =========================================================
# HELPER - CONVERT DATABASE TIME TO PYTHON TIME
# =========================================================

def convert_db_time(value):

    if value is None:
        return None

    if isinstance(value, time):
        return value

    if isinstance(value, datetime):
        return value.time()

    if isinstance(value, timedelta):

        total_seconds = int(value.total_seconds())

        hours = (total_seconds // 3600) % 24
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60

        return time(hours, minutes, seconds)

    if isinstance(value, str):

        try:
            return datetime.strptime(
                value,
                "%H:%M:%S"
            ).time()

        except ValueError:

            try:
                return datetime.strptime(
                    value,
                    "%H:%M"
                ).time()

            except ValueError:
                return None

    return None


# =========================================================
# ATTENDANCE MODULE
# =========================================================

def show_attendance_module():

    # -----------------------------------------------------
    # INITIALIZE SESSION STATE
    # -----------------------------------------------------

    if "attendance_action" not in st.session_state:
        st.session_state.attendance_action = None

    st.markdown(
        '<div class="page-title">🕐 Attendance</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="page-subtitle">'
        'Employee Attendance Management'
        '</div>',
        unsafe_allow_html=True
    )

    # =====================================================
    # ACTION BUTTONS
    # =====================================================

    mark_col, update_col, delete_col, records_col, refresh_col = st.columns(5)

    # -----------------------------------------------------
    # MARK ATTENDANCE
    # -----------------------------------------------------

    with mark_col:

        if st.button(
            "➕ Mark Attendance",
            key="attendance_mark_button",
            use_container_width=True
        ):

            st.session_state.attendance_action = "mark"
            st.rerun()

    # -----------------------------------------------------
    # UPDATE ATTENDANCE
    # -----------------------------------------------------

    with update_col:

        if st.button(
            "✏️ Update Attendance",
            key="attendance_update_button",
            use_container_width=True
        ):

            st.session_state.attendance_action = "update"
            st.rerun()

    # -----------------------------------------------------
    # DELETE ATTENDANCE
    # -----------------------------------------------------

    with delete_col:

        if st.button(
            "❌ Delete Attendance",
            key="attendance_delete_button",
            use_container_width=True
        ):

            st.session_state.attendance_action = "delete"
            st.rerun()

    # -----------------------------------------------------
    # ATTENDANCE RECORDS
    # -----------------------------------------------------

    with records_col:

        if st.button(
            "📋 Attendance Records",
            key="attendance_records_button",
            use_container_width=True
        ):

            st.session_state.attendance_action = "records"
            st.rerun()

    # -----------------------------------------------------
    # REFRESH
    # -----------------------------------------------------

    with refresh_col:

        if st.button(
            "🔄 Refresh",
            key="attendance_refresh_button",
            use_container_width=True
        ):

            st.session_state.attendance_action = None
            st.rerun()

    st.divider()

    # =====================================================
    # SHOW SELECTED ACTION
    # =====================================================

    if st.session_state.attendance_action == "mark":

        show_mark_attendance()

    elif st.session_state.attendance_action == "update":

        show_update_attendance()

    elif st.session_state.attendance_action == "delete":

        show_delete_attendance()

    elif st.session_state.attendance_action == "records":

        show_attendance_records()

    else:

        show_attendance_records()


# =========================================================
# GET ACTIVE EMPLOYEES
# =========================================================

def get_active_employees():

    connection = None
    cursor = None

    try:

        connection = get_connection()

        if connection is None:
            return []

        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                employee_id,
                employee_code,
                first_name,
                last_name,
                status
            FROM employee
            WHERE LOWER(status) = 'active'
            ORDER BY employee_id
        """

        cursor.execute(query)

        return cursor.fetchall()

    except Exception as e:

        st.error(
            f"Unable to load employees: {e}"
        )

        return []

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()


# =========================================================
# GET ALL EMPLOYEES
# =========================================================

def get_all_employees():

    connection = None
    cursor = None

    try:

        connection = get_connection()

        if connection is None:
            return []

        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                employee_id,
                employee_code,
                first_name,
                last_name,
                status
            FROM employee
            ORDER BY employee_id
        """

        cursor.execute(query)

        return cursor.fetchall()

    except Exception as e:

        st.error(
            f"Unable to load employees: {e}"
        )

        return []

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()


# =========================================================
# CHECK DUPLICATE ATTENDANCE
# =========================================================

def attendance_exists(employee_id, attendance_date, exclude_id=None):

    connection = None
    cursor = None

    try:

        connection = get_connection()

        if connection is None:
            return False

        cursor = connection.cursor()

        if exclude_id is None:

            query = """
                SELECT attendance_id
                FROM attendance
                WHERE employee_id = %s
                AND attendance_date = %s
                LIMIT 1
            """

            values = (
                employee_id,
                attendance_date
            )

        else:

            query = """
                SELECT attendance_id
                FROM attendance
                WHERE employee_id = %s
                AND attendance_date = %s
                AND attendance_id <> %s
                LIMIT 1
            """

            values = (
                employee_id,
                attendance_date,
                exclude_id
            )

        cursor.execute(
            query,
            values
        )

        result = cursor.fetchone()

        return result is not None

    except Exception as e:

        st.error(
            f"Unable to check duplicate attendance: {e}"
        )

        return False

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()


# =========================================================
# MARK ATTENDANCE
# =========================================================

def show_mark_attendance():

    st.subheader("➕ Mark Attendance")

    employees = get_active_employees()

    if not employees:

        st.info(
            "No active employees available."
        )

        return

    # =====================================================
    # EMPLOYEE OPTIONS
    # =====================================================

    employee_options = {}

    for employee in employees:

        label = (
            f'{employee["employee_id"]} - '
            f'{employee["employee_code"]} - '
            f'{employee["first_name"]} '
            f'{employee["last_name"]}'
        )

        employee_options[label] = employee["employee_id"]

    # =====================================================
    # FORM
    # =====================================================

    with st.form("mark_attendance_form"):

        selected_employee = st.selectbox(
            "Select Employee *",
            list(employee_options.keys()),
            key="mark_attendance_employee"
        )

        selected_employee_id = employee_options[
            selected_employee
        ]

        col1, col2 = st.columns(2)

        # -------------------------------------------------
        # LEFT COLUMN
        # -------------------------------------------------

        with col1:

            attendance_date = st.date_input(
                "Attendance Date *",
                value=date.today(),
                key="mark_attendance_date"
            )

            attendance_status = st.selectbox(
                "Attendance Status *",
                [
                    "present",
                    "absent",
                    "On leave",
                    "half day",
                    "late",
                    "work from home"
                ],
                key="mark_attendance_status"
            )

        # -------------------------------------------------
        # RIGHT COLUMN
        # -------------------------------------------------

        with col2:

            check_in = st.time_input(
                "Check In",
                value=time(8, 0),
                key="mark_attendance_check_in"
            )

            check_out = st.time_input(
                "Check Out",
                value=time(8, 0),
                key="mark_attendance_check_out"
            )

        remarks = st.text_area(
            "Remarks",
            max_chars=300,
            placeholder="Enter remarks if required...",
            key="mark_attendance_remarks"
        )

        st.divider()

        submit = st.form_submit_button(
            "💾 Save Attendance",
            use_container_width=True
        )

    # =====================================================
    # PROCESS
    # =====================================================

    if submit:

        # -------------------------------------------------
        # FUTURE DATE
        # -------------------------------------------------

        if attendance_date > date.today():

            st.error(
                "❌ Attendance date cannot be a future date."
            )

            return

        # -------------------------------------------------
        # DUPLICATE CHECK
        # -------------------------------------------------

        if attendance_exists(
            selected_employee_id,
            attendance_date
        ):

            st.error(
                "❌ Attendance already exists for this employee on this date."
            )

            return

        # -------------------------------------------------
        # ABSENT VALIDATION
        # -------------------------------------------------

        if attendance_status == "absent":

            check_in = None
            check_out = None

        # -------------------------------------------------
        # TIME VALIDATION
        # -------------------------------------------------

        if (
            check_in is not None
            and check_out is not None
            and check_out <= check_in
        ):

            st.error(
                "❌ Check-out time must be greater than check-in time."
            )

            return

        # -------------------------------------------------
        # DATABASE
        # -------------------------------------------------

        connection = None
        cursor = None

        try:

            connection = get_connection()

            if connection is None:

                st.error(
                    "Unable to connect to MySQL database."
                )

                return

            cursor = connection.cursor()

            query = """
                INSERT INTO attendance (
                    employee_id,
                    attendance_date,
                    check_in,
                    check_out,
                    attendance_status,
                    remarks
                )
                VALUES (
                    %s,
                    %s,
                    %s,
                    %s,
                    %s,
                    %s
                )
            """

            values = (
                selected_employee_id,
                attendance_date,
                check_in,
                check_out,
                attendance_status,
                remarks.strip() if remarks else None
            )

            cursor.execute(
                query,
                values
            )

            connection.commit()

            st.success(
                "✅ Attendance marked successfully."
            )

            st.session_state.attendance_action = "records"

            st.rerun()

        except Exception as e:

            if connection:
                connection.rollback()

            error_message = str(e).lower()

            if (
                "unique_employee_attendance_date"
                in error_message
                or "duplicate entry"
                in error_message
            ):

                st.error(
                    "❌ Attendance already exists for this employee on this date."
                )

            else:

                st.error(
                    f"❌ Unable to mark attendance: {e}"
                )

        finally:

            if cursor:
                cursor.close()

            if connection:
                connection.close()


# =========================================================
# GET ATTENDANCE RECORDS
# =========================================================

def get_attendance_records():

    connection = None
    cursor = None

    try:

        connection = get_connection()

        if connection is None:
            return []

        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                a.attendance_id,
                a.employee_id,
                e.employee_code,
                e.first_name,
                e.last_name,
                a.attendance_date,
                a.check_in,
                a.check_out,
                a.attendance_status,
                a.remarks,
                a.created_at,
                a.total_hrs
            FROM attendance a
            INNER JOIN employee e
                ON a.employee_id = e.employee_id
            ORDER BY
                a.attendance_date DESC,
                a.attendance_id DESC
        """

        cursor.execute(query)

        return cursor.fetchall()

    except Exception as e:

        st.error(
            f"Unable to fetch attendance records: {e}"
        )

        return []

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()


# =========================================================
# UPDATE ATTENDANCE
# =========================================================

def show_update_attendance():

    st.subheader("✏️ Update Attendance")

    attendance_records = get_attendance_records()

    if not attendance_records:

        st.info(
            "No attendance records available for update."
        )

        return

    # =====================================================
    # ATTENDANCE OPTIONS
    # =====================================================

    attendance_options = {}

    for record in attendance_records:

        label = (
            f'{record["attendance_id"]} - '
            f'{record["employee_code"]} - '
            f'{record["first_name"]} '
            f'{record["last_name"]} - '
            f'{record["attendance_date"]} - '
            f'{record["attendance_status"]}'
        )

        attendance_options[label] = record["attendance_id"]

    selected_record = st.selectbox(
        "Select Attendance *",
        list(attendance_options.keys()),
        key="update_attendance_select"
    )

    selected_attendance_id = attendance_options[
        selected_record
    ]

    # =====================================================
    # GET SELECTED RECORD
    # =====================================================

    record = next(
        r
        for r in attendance_records
        if r["attendance_id"] == selected_attendance_id
    )

    # =====================================================
    # CONVERT DATABASE TIME
    # =====================================================

    existing_check_in = convert_db_time(
        record["check_in"]
    )

    existing_check_out = convert_db_time(
        record["check_out"]
    )

    # =====================================================
    # FORM
    # =====================================================

    with st.form("update_attendance_form"):

        st.write(
            f'**Employee:** '
            f'{record["employee_code"]} - '
            f'{record["first_name"]} '
            f'{record["last_name"]}'
        )

        col1, col2 = st.columns(2)

        # -------------------------------------------------
        # LEFT COLUMN
        # -------------------------------------------------

        with col1:

            attendance_date = st.date_input(
                "Attendance Date *",
                value=record["attendance_date"],
                key="update_attendance_date"
            )

            status_options = [
                "present",
                "absent",
                "On leave",
                "half day",
                "late",
                "work from home"
            ]

            current_status = (
                record["attendance_status"]
            )

            status_index = (
                status_options.index(current_status)
                if current_status in status_options
                else 0
            )

            attendance_status = st.selectbox(
                "Attendance Status *",
                status_options,
                index=status_index,
                key="update_attendance_status"
            )

        # -------------------------------------------------
        # RIGHT COLUMN
        # -------------------------------------------------

        with col2:

            check_in = st.time_input(
                "Check In",
                value=(
                    existing_check_in
                    if existing_check_in is not None
                    else time(8, 0)
                ),
                key="update_attendance_check_in"
            )

            check_out = st.time_input(
                "Check Out",
                value=(
                    existing_check_out
                    if existing_check_out is not None
                    else time(8, 0)
                ),
                key="update_attendance_check_out"
            )

        remarks = st.text_area(
            "Remarks",
            value=record["remarks"] or "",
            max_chars=300,
            key="update_attendance_remarks"
        )

        st.divider()

        # -------------------------------------------------
        # IMPORTANT
        # -------------------------------------------------
        # This is the required submit button.
        # -------------------------------------------------

        update_button = st.form_submit_button(
            "💾 Update Attendance",
            use_container_width=True
        )

    # =====================================================
    # PROCESS UPDATE
    # =====================================================

    if update_button:

        # -------------------------------------------------
        # FUTURE DATE
        # -------------------------------------------------

        if attendance_date > date.today():

            st.error(
                "❌ Attendance date cannot be a future date."
            )

            return

        # -------------------------------------------------
        # DUPLICATE CHECK
        # -------------------------------------------------
        # Same employee + same date is not allowed.
        # Current record is excluded.
        # -------------------------------------------------

        if attendance_exists(
            record["employee_id"],
            attendance_date,
            exclude_id=selected_attendance_id
        ):

            st.error(
                "❌ Another attendance already exists "
                "for this employee on this date."
            )

            return

        # -------------------------------------------------
        # ABSENT
        # -------------------------------------------------

        if attendance_status == "absent":

            check_in = None
            check_out = None

        # -------------------------------------------------
        # TIME VALIDATION
        # -------------------------------------------------

        if (
            check_in is not None
            and check_out is not None
            and check_out <= check_in
        ):

            st.error(
                "❌ Check-out time must be greater than check-in time."
            )

            return

        # -------------------------------------------------
        # DATABASE
        # -------------------------------------------------

        connection = None
        cursor = None

        try:

            connection = get_connection()

            if connection is None:

                st.error(
                    "Unable to connect to MySQL database."
                )

                return

            cursor = connection.cursor()

            query = """
                UPDATE attendance
                SET
                    attendance_date = %s,
                    check_in = %s,
                    check_out = %s,
                    attendance_status = %s,
                    remarks = %s
                WHERE attendance_id = %s
            """

            values = (
                attendance_date,
                check_in,
                check_out,
                attendance_status,
                remarks.strip() if remarks else None,
                selected_attendance_id
            )

            cursor.execute(
                query,
                values
            )

            connection.commit()

            st.success(
                "✅ Attendance updated successfully."
            )

            st.session_state.attendance_action = "records"

            st.rerun()

        except Exception as e:

            if connection:
                connection.rollback()

            error_message = str(e).lower()

            if (
                "unique_employee_attendance_date"
                in error_message
                or "duplicate entry"
                in error_message
            ):

                st.error(
                    "❌ Another attendance already exists "
                    "for this employee on this date."
                )

            else:

                st.error(
                    f"❌ Unable to update attendance: {e}"
                )

        finally:

            if cursor:
                cursor.close()

            if connection:
                connection.close()


# =========================================================
# DELETE ATTENDANCE
# =========================================================

def show_delete_attendance():

    st.subheader("❌ Delete Attendance")

    attendance_records = get_attendance_records()

    if not attendance_records:

        st.info(
            "No attendance records available for deletion."
        )

        return

    # =====================================================
    # OPTIONS
    # =====================================================

    attendance_options = {}

    for record in attendance_records:

        label = (
            f'{record["attendance_id"]} - '
            f'{record["employee_code"]} - '
            f'{record["first_name"]} '
            f'{record["last_name"]} - '
            f'{record["attendance_date"]} - '
            f'{record["attendance_status"]}'
        )

        attendance_options[label] = record["attendance_id"]

    selected_record = st.selectbox(
        "Select Attendance to Delete *",
        list(attendance_options.keys()),
        key="delete_attendance_select"
    )

    selected_attendance_id = attendance_options[
        selected_record
    ]

    record = next(
        r
        for r in attendance_records
        if r["attendance_id"] == selected_attendance_id
    )

    st.divider()

    # =====================================================
    # DETAILS
    # =====================================================

    st.markdown(
        "### 🕐 Attendance Details"
    )

    col1, col2 = st.columns(2)

    with col1:

        st.write(
            f'**Attendance ID:** '
            f'{record["attendance_id"]}'
        )

        st.write(
            f'**Employee:** '
            f'{record["employee_code"]} - '
            f'{record["first_name"]} '
            f'{record["last_name"]}'
        )

        st.write(
            f'**Attendance Date:** '
            f'{record["attendance_date"]}'
        )

        st.write(
            f'**Check In:** '
            f'{record["check_in"] or ""}'
        )

    with col2:

        st.write(
            f'**Check Out:** '
            f'{record["check_out"] or ""}'
        )

        st.write(
            f'**Total Hours:** '
            f'{record["total_hrs"] or ""}'
        )

        st.write(
            f'**Status:** '
            f'{record["attendance_status"] or ""}'
        )

        st.write(
            f'**Remarks:** '
            f'{record["remarks"] or ""}'
        )

    st.divider()

    # =====================================================
    # CONFIRMATION
    # =====================================================

    confirm_delete = st.checkbox(
        "I understand that I am deleting this attendance record.",
        key="confirm_attendance_delete"
    )

    delete_button = st.button(
        "🗑️ Delete Attendance",
        type="primary",
        disabled=not confirm_delete,
        use_container_width=True,
        key="execute_attendance_delete"
    )

    # =====================================================
    # DELETE PROCESS
    # =====================================================

    if delete_button:

        connection = None
        cursor = None

        try:

            connection = get_connection()

            if connection is None:

                st.error(
                    "Unable to connect to MySQL database."
                )

                return

            cursor = connection.cursor()

            query = """
                DELETE FROM attendance
                WHERE attendance_id = %s
            """

            cursor.execute(
                query,
                (selected_attendance_id,)
            )

            connection.commit()

            st.success(
                "✅ Attendance deleted successfully."
            )

            st.session_state.attendance_action = "records"

            st.rerun()

        except Exception as e:

            if connection:
                connection.rollback()

            st.error(
                f"❌ Attendance could not be deleted: {e}"
            )

        finally:

            if cursor:
                cursor.close()

            if connection:
                connection.close()


# =========================================================
# ATTENDANCE RECORDS
# =========================================================

def show_attendance_records():

    st.subheader("📋 Attendance Records")

    records = get_attendance_records()

    if not records:

        st.info(
            "No attendance records found."
        )

        return

    # =====================================================
    # SEARCH
    # =====================================================

    search_text = st.text_input(
        "🔎 Search Attendance",
        placeholder=(
            "Search by employee ID, code, name or status..."
        ),
        key="attendance_search"
    )

    # =====================================================
    # FILTER
    # =====================================================

    if search_text:

        search_text = search_text.lower().strip()

        records = [

            record

            for record in records

            if (
                search_text in str(
                    record["employee_id"]
                ).lower()

                or search_text in str(
                    record["employee_code"] or ""
                ).lower()

                or search_text in str(
                    record["first_name"] or ""
                ).lower()

                or search_text in str(
                    record["last_name"] or ""
                ).lower()

                or search_text in str(
                    record["attendance_status"] or ""
                ).lower()

                or search_text in str(
                    record["attendance_date"] or ""
                ).lower()
            )
        ]

    # =====================================================
    # DISPLAY DATA
    # =====================================================

    display_data = []

    for record in records:

        display_data.append({

            "Attendance ID":
                record["attendance_id"],

            "Employee ID":
                record["employee_id"],

            "Employee Code":
                record["employee_code"] or "",

            "Employee Name":
                f'{record["first_name"] or ""} '
                f'{record["last_name"] or ""}',

            "Attendance Date":
                record["attendance_date"] or "",

            "Check In":
                record["check_in"] or "",

            "Check Out":
                record["check_out"] or "",

            "Total Hours":
                record["total_hrs"] or "",

            "Status":
                record["attendance_status"] or "",

            "Remarks":
                record["remarks"] or "",

            "Created At":
                record["created_at"] or ""
        })

    # =====================================================
    # NO SEARCH RESULT
    # =====================================================

    if not display_data:

        st.warning(
            "No attendance found for your search."
        )

        return

    # =====================================================
    # DATAFRAME
    # =====================================================

    df = pd.DataFrame(display_data)

    # =====================================================
    # STATUS COLORS
    # =====================================================

    def attendance_status_color(value):

        value = str(value).strip().lower()

        if value == "present":

            return (
                "background-color: #d1fae5;"
                "color: #166534;"
                "font-weight: 700;"
            )

        elif value == "absent":

            return (
                "background-color: #fee2e2;"
                "color: #991b1b;"
                "font-weight: 700;"
            )

        elif value == "on leave":

            return (
                "background-color: #fef3c7;"
                "color: #92400e;"
                "font-weight: 700;"
            )

        elif value == "half day":

            return (
                "background-color: #dbeafe;"
                "color: #1e40af;"
                "font-weight: 700;"
            )

        elif value == "late":

            return (
                "background-color: #ffedd5;"
                "color: #9a3412;"
                "font-weight: 700;"
            )

        elif value == "work from home":

            return (
                "background-color: #ede9fe;"
                "color: #6b21a8;"
                "font-weight: 700;"
            )

        return ""

    # =====================================================
    # APPLY STYLE
    # =====================================================

    styled_df = df.style.map(
        attendance_status_color,
        subset=["Status"]
    )

    # =====================================================
    # SHOW TABLE
    # =====================================================

    st.dataframe(
        styled_df,
        use_container_width=True,
        hide_index=True
    )