import streamlit as st
import pandas as pd
from datetime import date

from database import get_connection


# =========================================================
# LEAVE MODULE
# =========================================================

def show_leave_module():

    st.markdown(
        '<div class="page-title">🏖️ Leave Management</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="page-subtitle">'
        'Employee Leave Request Management'
        '</div>',
        unsafe_allow_html=True
    )

    # =====================================================
    # ACTION BUTTONS
    # =====================================================

    apply_col, update_col, delete_col, records_col, backup_col, refresh_col = st.columns(6)

    # -----------------------------------------------------
    # APPLY LEAVE
    # -----------------------------------------------------

    with apply_col:

        if st.button(
            "➕ Apply Leave",
            key="leave_apply_button",
            use_container_width=True
        ):

            st.session_state.leave_action = "apply"
            st.rerun()

    # -----------------------------------------------------
    # UPDATE LEAVE
    # -----------------------------------------------------

    with update_col:

        if st.button(
            "✏️ Update Leave",
            key="leave_update_button",
            use_container_width=True
        ):

            st.session_state.leave_action = "update"
            st.rerun()

    # -----------------------------------------------------
    # DELETE LEAVE
    # -----------------------------------------------------

    with delete_col:

        if st.button(
            "❌ Delete Leave",
            key="leave_delete_button",
            use_container_width=True
        ):

            st.session_state.leave_action = "delete"
            st.rerun()

    # -----------------------------------------------------
    # LEAVE RECORDS
    # -----------------------------------------------------

    with records_col:

        if st.button(
            "📋 Leave Records",
            key="leave_records_button",
            use_container_width=True
        ):

            st.session_state.leave_action = "records"
            st.rerun()

    # -----------------------------------------------------
    # DELETED BACKUP
    # -----------------------------------------------------

    with backup_col:

        if st.button(
            "🗑️ Deleted Backup",
            key="leave_backup_button",
            use_container_width=True
        ):

            st.session_state.leave_action = "backup"
            st.rerun()

    # -----------------------------------------------------
    # REFRESH
    # -----------------------------------------------------

    with refresh_col:

        if st.button(
            "🔄 Refresh",
            key="leave_refresh_button",
            use_container_width=True
        ):

            st.session_state.leave_action = None
            st.rerun()

    st.divider()

    # =====================================================
    # ACTION SELECT
    # =====================================================

    if st.session_state.leave_action == "apply":

        show_apply_leave()

    elif st.session_state.leave_action == "update":

        show_update_leave()

    elif st.session_state.leave_action == "delete":

        show_delete_leave()

    elif st.session_state.leave_action == "records":

        show_leave_records()

    elif st.session_state.leave_action == "backup":

        show_deleted_leave_backup()

    else:

        show_leave_records()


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
# GET LEAVE RECORDS
# =========================================================

def get_leave_records():

    connection = None
    cursor = None

    try:

        connection = get_connection()

        if connection is None:
            return []

        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                l.leave_id,
                l.employee_id,
                e.employee_code,
                e.first_name,
                e.last_name,
                l.leave_type,
                l.from_date,
                l.to_date,
                l.reason,
                l.status,
                l.applied_at,
                l.approved_by,
                l.approved_at,
                l.total_days
            FROM leave_request l
            INNER JOIN employee e
                ON l.employee_id = e.employee_id
            ORDER BY
                l.from_date DESC,
                l.leave_id DESC
        """

        cursor.execute(query)

        return cursor.fetchall()

    except Exception as e:

        st.error(
            f"Unable to fetch leave records: {e}"
        )

        return []

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()


# =========================================================
# APPLY LEAVE
# =========================================================

def show_apply_leave():

    st.subheader("➕ Apply Leave")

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

    with st.form("apply_leave_form"):

        selected_employee = st.selectbox(
            "Select Employee *",
            list(employee_options.keys()),
            key="apply_leave_employee"
        )

        selected_employee_id = employee_options[
            selected_employee
        ]

        col1, col2 = st.columns(2)

        with col1:

            leave_type = st.selectbox(
                "Leave Type *",
                [
                    "casual",
                    "sick",
                    "earned",
                    "maternity",
                    "paternity",
                    "unpaid"
                ],
                key="apply_leave_type"
            )

        with col2:

            from_date = st.date_input(
                "From Date *",
                value=date.today(),
                key="apply_leave_from_date"
            )

        to_date = st.date_input(
            "To Date *",
            value=date.today(),
            key="apply_leave_to_date"
        )

        # =================================================
        # TOTAL DAYS PREVIEW
        # =================================================

        if to_date >= from_date:

            total_days = (
                to_date - from_date
            ).days + 1

        else:

            total_days = 0

        st.info(
            f"📅 Total Leave Days: **{total_days}**"
        )

        reason = st.text_area(
            "Reason *",
            max_chars=400,
            placeholder="Enter reason for leave...",
            key="apply_leave_reason"
        )

        st.divider()

        submit = st.form_submit_button(
            "💾 Apply Leave",
            use_container_width=True
        )

    # =====================================================
    # PROCESS
    # =====================================================

    if submit:

        if from_date < date.today():

            st.error(
                "❌ Leave cannot start on a past date."
            )

            return

        if to_date < from_date:

            st.error(
                "❌ To Date cannot be earlier than From Date."
            )

            return

        calculated_days = (
            to_date - from_date
        ).days + 1

        if calculated_days > 30:

            st.error(
                "❌ Leave cannot exceed 30 days."
            )

            return

        if not reason or not reason.strip():

            st.error(
                "❌ Leave reason is mandatory."
            )

            return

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
                INSERT INTO leave_request
                (
                    employee_id,
                    leave_type,
                    from_date,
                    to_date,
                    reason,
                    status,
                    applied_at
                )
                VALUES
                (
                    %s,
                    %s,
                    %s,
                    %s,
                    %s,
                    'pending',
                    NOW()
                )
            """

            values = (
                selected_employee_id,
                leave_type,
                from_date,
                to_date,
                reason.strip()
            )

            cursor.execute(
                query,
                values
            )

            connection.commit()

            st.success(
                "✅ Leave applied successfully."
            )

            st.session_state.leave_action = "records"

            st.rerun()

        except Exception as e:

            if connection:
                connection.rollback()

            error_message = str(e)

            if "overlapping leave" in error_message.lower():

                st.error(
                    "❌ Employee already has leave for overlapping dates."
                )

            elif "Employee already has" in error_message:

                st.error(
                    "❌ Employee already has leave for these dates."
                )

            else:

                st.error(
                    f"❌ Unable to apply leave: {e}"
                )

        finally:

            if cursor:
                cursor.close()

            if connection:
                connection.close()


# =========================================================
# UPDATE LEAVE
# =========================================================

def show_update_leave():

    st.subheader("✏️ Update Leave")

    leave_records = get_leave_records()

    if not leave_records:

        st.info(
            "No leave records available for update."
        )

        return

    # =====================================================
    # OPTIONS
    # =====================================================

    leave_options = {}

    for record in leave_records:

        label = (
            f'{record["leave_id"]} - '
            f'{record["employee_code"]} - '
            f'{record["first_name"]} '
            f'{record["last_name"]} - '
            f'{record["from_date"]} to '
            f'{record["to_date"]} - '
            f'{record["status"]}'
        )

        leave_options[label] = record["leave_id"]

    selected_record = st.selectbox(
        "Select Leave *",
        list(leave_options.keys()),
        key="update_leave_select"
    )

    selected_leave_id = leave_options[
        selected_record
    ]

    record = next(
        r
        for r in leave_records
        if r["leave_id"] == selected_leave_id
    )

    # =====================================================
    # APPROVED LEAVE
    # =====================================================

    if record["status"] == "approved":

        st.warning(
            "⚠️ Approved leave cannot be edited."
        )

        return

    # =====================================================
    # FORM
    # =====================================================

    with st.form("update_leave_form"):

        st.write(
            f'**Employee:** '
            f'{record["employee_code"]} - '
            f'{record["first_name"]} '
            f'{record["last_name"]}'
        )

        col1, col2 = st.columns(2)

        with col1:

            leave_type_options = [
                "casual",
                "sick",
                "earned",
                "maternity",
                "paternity",
                "unpaid"
            ]

            current_leave_type = record["leave_type"]

            leave_type_index = (
                leave_type_options.index(
                    current_leave_type
                )
                if current_leave_type in leave_type_options
                else 0
            )

            leave_type = st.selectbox(
                "Leave Type *",
                leave_type_options,
                index=leave_type_index,
                key="update_leave_type"
            )

        with col2:

            status_options = [
                "pending",
                "approved",
                "reject"
            ]

            current_status = record["status"]

            status_index = (
                status_options.index(
                    current_status
                )
                if current_status in status_options
                else 0
            )

            status = st.selectbox(
                "Status *",
                status_options,
                index=status_index,
                key="update_leave_status"
            )

        col3, col4 = st.columns(2)

        with col3:

            from_date = st.date_input(
                "From Date *",
                value=record["from_date"],
                key="update_leave_from_date"
            )

        with col4:

            to_date = st.date_input(
                "To Date *",
                value=record["to_date"],
                key="update_leave_to_date"
            )

        # =================================================
        # TOTAL DAYS
        # =================================================

        if to_date >= from_date:

            total_days = (
                to_date - from_date
            ).days + 1

        else:

            total_days = 0

        st.info(
            f"📅 Total Leave Days: **{total_days}**"
        )

        reason = st.text_area(
            "Reason *",
            value=record["reason"] or "",
            max_chars=400,
            key="update_leave_reason"
        )

        # =================================================
        # APPROVAL INFORMATION
        # =================================================

        approved_by = st.text_input(
            "Approved By",
            value=record["approved_by"] or "",
            max_chars=300,
            key="update_leave_approved_by"
        )

        st.divider()

        update_button = st.form_submit_button(
            "💾 Update Leave",
            use_container_width=True
        )

    # =====================================================
    # PROCESS
    # =====================================================

    if update_button:

        if from_date < date.today():

            st.error(
                "❌ Leave cannot start on a past date."
            )

            return

        if to_date < from_date:

            st.error(
                "❌ To Date cannot be earlier than From Date."
            )

            return

        calculated_days = (
            to_date - from_date
        ).days + 1

        if calculated_days > 30:

            st.error(
                "❌ Leave cannot exceed 30 days."
            )

            return

        if not reason or not reason.strip():

            st.error(
                "❌ Leave reason is mandatory."
            )

            return

        if status == "approved":

            if not approved_by.strip():

                st.error(
                    "❌ Approved By is mandatory."
                )

                return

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
                UPDATE leave_request
                SET
                    leave_type = %s,
                    from_date = %s,
                    to_date = %s,
                    reason = %s,
                    status = %s,
                    approved_by = %s,
                    total_days = %s
                WHERE leave_id = %s
            """

            values = (
                leave_type,
                from_date,
                to_date,
                reason.strip(),
                status,
                approved_by.strip()
                if approved_by
                else None,
                calculated_days,
                selected_leave_id
            )

            cursor.execute(
                query,
                values
            )

            connection.commit()

            st.success(
                "✅ Leave updated successfully."
            )

            st.session_state.leave_action = "records"

            st.rerun()

        except Exception as e:

            if connection:
                connection.rollback()

            error_message = str(e)

            if "overlapping leave" in error_message.lower():

                st.error(
                    "❌ Employee already has overlapping leave."
                )

            else:

                st.error(
                    f"❌ Unable to update leave: {e}"
                )

        finally:

            if cursor:
                cursor.close()

            if connection:
                connection.close()


# =========================================================
# DELETE LEAVE
# =========================================================

def show_delete_leave():

    st.subheader("❌ Delete Leave")

    leave_records = get_leave_records()

    if not leave_records:

        st.info(
            "No leave records available for deletion."
        )

        return

    # =====================================================
    # OPTIONS
    # =====================================================

    leave_options = {}

    for record in leave_records:

        label = (
            f'{record["leave_id"]} - '
            f'{record["employee_code"]} - '
            f'{record["first_name"]} '
            f'{record["last_name"]} - '
            f'{record["from_date"]} to '
            f'{record["to_date"]} - '
            f'{record["status"]}'
        )

        leave_options[label] = record["leave_id"]

    selected_record = st.selectbox(
        "Select Leave to Delete *",
        list(leave_options.keys()),
        key="delete_leave_select"
    )

    selected_leave_id = leave_options[
        selected_record
    ]

    record = next(
        r
        for r in leave_records
        if r["leave_id"] == selected_leave_id
    )

    # =====================================================
    # DETAILS
    # =====================================================

    st.divider()

    st.markdown(
        "### 🏖️ Leave Details"
    )

    col1, col2 = st.columns(2)

    with col1:

        st.write(
            f'**Leave ID:** '
            f'{record["leave_id"]}'
        )

        st.write(
            f'**Employee:** '
            f'{record["employee_code"]} - '
            f'{record["first_name"]} '
            f'{record["last_name"]}'
        )

        st.write(
            f'**Leave Type:** '
            f'{record["leave_type"] or ""}'
        )

        st.write(
            f'**From Date:** '
            f'{record["from_date"]}'
        )

        st.write(
            f'**To Date:** '
            f'{record["to_date"]}'
        )

    with col2:

        st.write(
            f'**Total Days:** '
            f'{record["total_days"] or ""}'
        )

        st.write(
            f'**Status:** '
            f'{record["status"] or ""}'
        )

        st.write(
            f'**Reason:** '
            f'{record["reason"] or ""}'
        )

        st.write(
            f'**Applied At:** '
            f'{record["applied_at"] or ""}'
        )

        st.write(
            f'**Approved By:** '
            f'{record["approved_by"] or ""}'
        )

        st.write(
            f'**Approved At:** '
            f'{record["approved_at"] or ""}'
        )

    # =====================================================
    # APPROVED CHECK
    # =====================================================

    if record["status"] == "approved":

        st.error(
            "❌ Approved leave cannot be deleted."
        )

        return

    st.divider()

    # =====================================================
    # CONFIRMATION
    # =====================================================

    confirm_delete = st.checkbox(
        "I understand that I am deleting this leave request.",
        key="confirm_leave_delete"
    )

    delete_button = st.button(
        "🗑️ Delete Leave",
        type="primary",
        disabled=not confirm_delete,
        use_container_width=True,
        key="execute_leave_delete"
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

            # =================================================
            # STEP 1 - BACKUP THE COMPLETE RECORD
            # =================================================

            backup_query = """
                INSERT INTO deleted_leave_backup
                (
                    leave_id,
                    employee_id,
                    leave_type,
                    from_date,
                    to_date,
                    reason,
                    status,
                    applied_at,
                    approved_by,
                    approved_at,
                    deleted_at,
                    total_days
                )
                VALUES
                (
                    %s,
                    %s,
                    %s,
                    %s,
                    %s,
                    %s,
                    %s,
                    %s,
                    %s,
                    %s,
                    NOW(),
                    %s
                )
            """

            backup_values = (
                record["leave_id"],
                record["employee_id"],
                record["leave_type"],
                record["from_date"],
                record["to_date"],
                record["reason"],
                record["status"],
                record["applied_at"],
                record["approved_by"],
                record["approved_at"],
                record["total_days"]
            )

            cursor.execute(
                backup_query,
                backup_values
            )

            # =================================================
            # STEP 2 - DELETE ORIGINAL RECORD
            # =================================================

            delete_query = """
                DELETE FROM leave_request
                WHERE leave_id = %s
            """

            cursor.execute(
                delete_query,
                (selected_leave_id,)
            )

            # =================================================
            # STEP 3 - CHECK DELETE
            # =================================================

            if cursor.rowcount != 1:

                raise Exception(
                    "Leave record could not be deleted."
                )

            # =================================================
            # STEP 4 - COMMIT BOTH OPERATIONS
            # =================================================

            connection.commit()

            st.success(
                "✅ Leave deleted successfully and complete backup saved."
            )

            st.session_state.leave_action = "records"

            st.rerun()

        except Exception as e:

            if connection:

                connection.rollback()

            st.error(
                f"❌ Leave could not be deleted. "
                f"Backup was also rolled back. Error: {e}"
            )

        finally:

            if cursor:
                cursor.close()

            if connection:
                connection.close()


# =========================================================
# LEAVE RECORDS
# =========================================================

def show_leave_records():

    st.subheader("📋 Leave Records")

    records = get_leave_records()

    if not records:

        st.info(
            "No leave records found."
        )

        return

    # =====================================================
    # SEARCH
    # =====================================================

    search_text = st.text_input(
        "🔎 Search Leave",
        placeholder=(
            "Search by employee ID, code, name, "
            "leave type or status..."
        ),
        key="leave_search"
    )

    # =====================================================
    # FILTER
    # =====================================================

    if search_text:

        search_text = (
            search_text
            .lower()
            .strip()
        )

        records = [
            record
            for record in records
            if (
                search_text in str(
                    record["leave_id"]
                ).lower()

                or search_text in str(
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
                    record["leave_type"] or ""
                ).lower()

                or search_text in str(
                    record["status"] or ""
                ).lower()

                or search_text in str(
                    record["from_date"] or ""
                ).lower()

                or search_text in str(
                    record["to_date"] or ""
                ).lower()
            )
        ]

    # =====================================================
    # DISPLAY DATA
    # =====================================================

    display_data = []

    for record in records:

        display_data.append({

            "Leave ID":
                record["leave_id"],

            "Employee ID":
                record["employee_id"],

            "Employee Code":
                record["employee_code"] or "",

            "Employee Name":
                f'{record["first_name"] or ""} '
                f'{record["last_name"] or ""}',

            "Leave Type":
                record["leave_type"] or "",

            "From Date":
                record["from_date"] or "",

            "To Date":
                record["to_date"] or "",

            "Total Days":
                record["total_days"] or "",

            "Reason":
                record["reason"] or "",

            "Status":
                record["status"] or "",

            "Applied At":
                record["applied_at"] or "",

            "Approved By":
                record["approved_by"] or "",

            "Approved At":
                record["approved_at"] or ""
        })

    if not display_data:

        st.warning(
            "No leave found for your search."
        )

        return

    df = pd.DataFrame(display_data)

    # =====================================================
    # STATUS COLORS
    # =====================================================

    def leave_status_color(value):

        value = str(value).strip().lower()

        if value == "pending":

            return (
                "background-color: #fef3c7;"
                "color: #92400e;"
                "font-weight: 700;"
            )

        elif value == "approved":

            return (
                "background-color: #d1fae5;"
                "color: #166534;"
                "font-weight: 700;"
            )

        elif value == "reject":

            return (
                "background-color: #fee2e2;"
                "color: #991b1b;"
                "font-weight: 700;"
            )

        return ""

    # =====================================================
    # APPLY STYLE
    # =====================================================

    styled_df = df.style.map(
        leave_status_color,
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


# =========================================================
# DELETED LEAVE BACKUP
# =========================================================

def show_deleted_leave_backup():

    st.subheader("🗑️ Deleted Leave Backup")

    st.markdown(
        "All deleted leave requests are stored here before deletion."
    )

    connection = None
    cursor = None

    try:

        connection = get_connection()

        if connection is None:

            st.error(
                "Unable to connect to MySQL database."
            )

            return

        cursor = connection.cursor(dictionary=True)

        # =================================================
        # GET BACKUP RECORDS
        # =================================================

        query = """
            SELECT
                backup_id,
                leave_id,
                employee_id,
                leave_type,
                from_date,
                to_date,
                reason,
                status,
                applied_at,
                approved_by,
                approved_at,
                deleted_at,
                total_days
            FROM deleted_leave_backup
            ORDER BY
                deleted_at DESC,
                backup_id DESC
        """

        cursor.execute(query)

        records = cursor.fetchall()

        # =================================================
        # NO RECORDS
        # =================================================

        if not records:

            st.info(
                "No deleted leave backup records found."
            )

            return

        # =================================================
        # SEARCH
        # =================================================

        search_text = st.text_input(
            "🔎 Search Deleted Leave",
            placeholder=(
                "Search by backup ID, leave ID, employee ID, "
                "leave type or status..."
            ),
            key="deleted_leave_search"
        )

        # =================================================
        # FILTER
        # =================================================

        if search_text:

            search_text = (
                search_text
                .lower()
                .strip()
            )

            records = [
                record
                for record in records
                if (
                    search_text in str(
                        record["backup_id"]
                    ).lower()

                    or search_text in str(
                        record["leave_id"]
                    ).lower()

                    or search_text in str(
                        record["employee_id"]
                    ).lower()

                    or search_text in str(
                        record["leave_type"] or ""
                    ).lower()

                    or search_text in str(
                        record["status"] or ""
                    ).lower()

                    or search_text in str(
                        record["reason"] or ""
                    ).lower()
                )
            ]

        # =================================================
        # NO SEARCH RESULT
        # =================================================

        if not records:

            st.warning(
                "No deleted leave found for your search."
            )

            return

        # =================================================
        # DISPLAY DATA
        # =================================================

        display_data = []

        for record in records:

            display_data.append({

                "Backup ID":
                    record["backup_id"],

                "Leave ID":
                    record["leave_id"],

                "Employee ID":
                    record["employee_id"],

                "Leave Type":
                    record["leave_type"] or "",

                "From Date":
                    record["from_date"] or "",

                "To Date":
                    record["to_date"] or "",

                "Total Days":
                    record["total_days"] or "",

                "Reason":
                    record["reason"] or "",

                "Status":
                    record["status"] or "",

                "Applied At":
                    record["applied_at"] or "",

                "Approved By":
                    record["approved_by"] or "",

                "Approved At":
                    record["approved_at"] or "",

                "Deleted At":
                    record["deleted_at"] or ""
            })

        df = pd.DataFrame(display_data)

        # =================================================
        # STATUS COLORS
        # =================================================

        def backup_status_color(value):

            value = str(value).strip().lower()

            if value == "pending":

                return (
                    "background-color: #fef3c7;"
                    "color: #92400e;"
                    "font-weight: 700;"
                )

            elif value == "approved":

                return (
                    "background-color: #d1fae5;"
                    "color: #166534;"
                    "font-weight: 700;"
                )

            elif value == "reject":

                return (
                    "background-color: #fee2e2;"
                    "color: #991b1b;"
                    "font-weight: 700;"
                )

            return ""

        # =================================================
        # APPLY STYLE
        # =================================================

        styled_df = df.style.map(
            backup_status_color,
            subset=["Status"]
        )

        # =================================================
        # SHOW TABLE
        # =================================================

        st.dataframe(
            styled_df,
            use_container_width=True,
            hide_index=True
        )

        # =================================================
        # TOTAL BACKUP COUNT
        # =================================================

        st.info(
            f"🗑️ Total Deleted Leave Records: **{len(records)}**"
        )

    except Exception as e:

        st.error(
            f"Unable to fetch deleted leave backup: {e}"
        )

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()