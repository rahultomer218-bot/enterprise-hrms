import streamlit as st
import pandas as pd
from datetime import date

from database import get_connection


# =========================================================
# EMPLOYEE MODULE
# =========================================================

def show_employee_module():

    st.markdown(
        '<div class="page-title">👨‍💼 Employees</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="page-subtitle">'
        'Employee Management'
        '</div>',
        unsafe_allow_html=True
    )

    # =====================================================
    # ACTION BUTTONS
    # =====================================================

    insert_col, update_col, delete_col, backup_col, refresh_col = st.columns(5)

    with insert_col:

        if st.button(
            "➕ Insert Employee",
            key="employee_insert_button",
            use_container_width=True
        ):

            st.session_state.employee_action = "insert"
            st.rerun()

    with update_col:

        if st.button(
            "✏️ Update Employee",
            key="employee_update_button",
            use_container_width=True
        ):

            st.session_state.employee_action = "update"
            st.rerun()

    with delete_col:

        if st.button(
            "❌ Delete Employee",
            key="employee_delete_button",
            use_container_width=True
        ):

            st.session_state.employee_action = "delete"
            st.rerun()

    with backup_col:

        if st.button(
            "🗑️ Deleted History",
            key="employee_deleted_history_button",
            use_container_width=True
        ):

            st.session_state.employee_action = "deleted_history"
            st.rerun()

    with refresh_col:

        if st.button(
            "🔄 Refresh",
            key="employee_refresh_button",
            use_container_width=True
        ):

            st.session_state.employee_action = None
            st.rerun()

    st.divider()

    # =====================================================
    # SELECT ACTION
    # =====================================================

    if st.session_state.employee_action == "insert":

        show_insert_employee_form()

    elif st.session_state.employee_action == "update":

        show_update_employee_form()

    elif st.session_state.employee_action == "delete":

        show_delete_employee_form()

    elif st.session_state.employee_action == "deleted_history":

        show_deleted_employee_history()

    else:

        show_employee_records()


# =========================================================
# INSERT EMPLOYEE
# =========================================================

def show_insert_employee_form():

    st.subheader("➕ Insert Employee")

    today = date.today()

    # Employee must be at least 18 years old
    eighteen_years_ago = date(
        today.year - 18,
        today.month,
        today.day
    )

    with st.form("insert_employee_form"):

        col1, col2 = st.columns(2)

        # =================================================
        # LEFT COLUMN
        # =================================================

        with col1:

            employee_code = st.text_input(
                "Employee Code *",
                placeholder="Enter employee code"
            )

            first_name = st.text_input(
                "First Name *",
                placeholder="Enter first name"
            )

            last_name = st.text_input(
                "Last Name *",
                placeholder="Enter last name"
            )

            gender = st.selectbox(
                "Gender",
                [
                    "Male",
                    "Female",
                    "Other"
                ],
                key="insert_gender"
            )

            dob = st.date_input(
                "Date of Birth *",
                min_value=date(1900, 1, 1),
                max_value=eighteen_years_ago,
                value=eighteen_years_ago,
                key="insert_dob"
            )

            email = st.text_input(
                "Email *",
                placeholder="example@gmail.com"
            )

        # =================================================
        # RIGHT COLUMN
        # =================================================

        with col2:

            mobile_no = st.text_input(
                "Mobile Number *",
                placeholder="Enter 10 digit mobile number"
            )

            department_id = st.number_input(
                "Department ID *",
                min_value=1,
                step=1,
                value=1,
                key="insert_department"
            )

            designation_id = st.number_input(
                "Designation ID *",
                min_value=1,
                step=1,
                value=1,
                key="insert_designation"
            )

            hire_date = st.date_input(
                "Hire Date *",
                value=today,
                key="insert_hire_date"
            )

            salary = st.number_input(
                "Salary *",
                min_value=0.0,
                step=1000.0,
                value=0.0,
                key="insert_salary"
            )

            # Database uses lowercase ENUM values
            status = st.selectbox(
                "Status",
                [
                    "active",
                    "inactive",
                    "resigned"
                ],
                key="insert_status"
            )

        st.divider()

        submit = st.form_submit_button(
            "💾 Save Employee",
            use_container_width=True
        )

    # =====================================================
    # INSERT PROCESS
    # =====================================================

    if submit:

        # -------------------------------------------------
        # BASIC VALIDATION
        # -------------------------------------------------

        if not employee_code.strip():

            st.error("Employee Code is required.")
            return

        if not first_name.strip():

            st.error("First Name is required.")
            return

        if not last_name.strip():

            st.error("Last Name is required.")
            return

        if not email.strip():

            st.error("Email is required.")
            return

        if not mobile_no.strip():

            st.error("Mobile Number is required.")
            return

        # -------------------------------------------------
        # AGE VALIDATION
        # -------------------------------------------------

        if dob > eighteen_years_ago:

            st.error(
                "❌ Employee must be at least 18 years old."
            )

            return

        # -------------------------------------------------
        # MOBILE VALIDATION
        # -------------------------------------------------

        if not mobile_no.isdigit():

            st.error(
                "❌ Mobile number must contain digits only."
            )

            return

        if len(mobile_no) != 10:

            st.error(
                "❌ Mobile number must contain exactly 10 digits."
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
                INSERT INTO employee (
                    employee_code,
                    first_name,
                    last_name,
                    gender,
                    dob,
                    email,
                    mobile_no,
                    department_id,
                    designation_id,
                    hire_date,
                    salary,
                    status
                )
                VALUES (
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
                    %s,
                    %s
                )
            """

            values = (
                employee_code.strip(),
                first_name.strip(),
                last_name.strip(),
                gender,
                dob,
                email.strip(),
                mobile_no.strip(),
                department_id,
                designation_id,
                hire_date,
                salary,
                status
            )

            cursor.execute(
                query,
                values
            )

            connection.commit()

            st.success(
                "✅ Employee inserted successfully."
            )

            st.session_state.employee_action = None

            st.rerun()

        except Exception as e:

            if connection:

                connection.rollback()

            st.error(
                f"❌ Unable to insert employee: {e}"
            )

        finally:

            if cursor:

                cursor.close()

            if connection:

                connection.close()


# =========================================================
# UPDATE EMPLOYEE
# =========================================================

def show_update_employee_form():

    st.subheader("✏️ Update Employee")

    employees = get_employee_records()

    if not employees:

        st.info(
            "No employees available for update."
        )

        return

    # =====================================================
    # EMPLOYEE SELECTION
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

    selected_employee = st.selectbox(
        "Select Employee *",
        list(employee_options.keys()),
        key="update_employee_select"
    )

    selected_employee_id = employee_options[
        selected_employee
    ]

    employee = next(
        emp
        for emp in employees
        if emp["employee_id"] == selected_employee_id
    )

    # =====================================================
    # UPDATE FORM
    # =====================================================

    with st.form("update_employee_form"):

        col1, col2 = st.columns(2)

        # =================================================
        # LEFT COLUMN
        # =================================================

        with col1:

            employee_code = st.text_input(
                "Employee Code *",
                value=employee["employee_code"] or "",
                key="update_employee_code"
            )

            first_name = st.text_input(
                "First Name *",
                value=employee["first_name"] or "",
                key="update_first_name"
            )

            last_name = st.text_input(
                "Last Name *",
                value=employee["last_name"] or "",
                key="update_last_name"
            )

            gender_options = [
                "Male",
                "Female",
                "Other"
            ]

            current_gender = employee["gender"]

            gender_index = (
                gender_options.index(current_gender)
                if current_gender in gender_options
                else 0
            )

            gender = st.selectbox(
                "Gender",
                gender_options,
                index=gender_index,
                key="update_gender"
            )

            current_dob = employee["dob"]

            if current_dob is None:

                current_dob = date(
                    date.today().year - 18,
                    date.today().month,
                    date.today().day
                )

            dob = st.date_input(
                "Date of Birth *",
                value=current_dob,
                min_value=date(1900, 1, 1),
                max_value=date(
                    date.today().year - 18,
                    date.today().month,
                    date.today().day
                ),
                key="update_dob"
            )

            email = st.text_input(
                "Email *",
                value=employee["email"] or "",
                key="update_email"
            )

        # =================================================
        # RIGHT COLUMN
        # =================================================

        with col2:

            mobile_no = st.text_input(
                "Mobile Number *",
                value=employee["mobile_no"] or "",
                key="update_mobile"
            )

            department_value = (
                int(employee["department_id"])
                if employee["department_id"] is not None
                else 1
            )

            designation_value = (
                int(employee["designation_id"])
                if employee["designation_id"] is not None
                else 1
            )

            department_id = st.number_input(
                "Department ID *",
                min_value=1,
                step=1,
                value=department_value,
                key="update_department"
            )

            designation_id = st.number_input(
                "Designation ID *",
                min_value=1,
                step=1,
                value=designation_value,
                key="update_designation"
            )

            current_hire_date = employee["hire_date"]

            if current_hire_date is None:

                current_hire_date = date.today()

            hire_date = st.date_input(
                "Hire Date *",
                value=current_hire_date,
                key="update_hire_date"
            )

            salary_value = (
                float(employee["salary"])
                if employee["salary"] is not None
                else 0.0
            )

            salary = st.number_input(
                "Salary *",
                min_value=0.0,
                step=1000.0,
                value=salary_value,
                key="update_salary"
            )

            # Database ENUM values
            status_options = [
                "active",
                "inactive",
                "resigned"
            ]

            current_status = str(
                employee["status"] or "active"
            ).lower()

            status_index = (
                status_options.index(current_status)
                if current_status in status_options
                else 0
            )

            status = st.selectbox(
                "Status",
                status_options,
                index=status_index,
                key="update_status"
            )

        st.divider()

        update_button = st.form_submit_button(
            "💾 Update Employee",
            use_container_width=True
        )

    # =====================================================
    # UPDATE PROCESS
    # =====================================================

    if update_button:

        if not employee_code.strip():

            st.error(
                "Employee Code is required."
            )

            return

        if not first_name.strip():

            st.error(
                "First Name is required."
            )

            return

        if not last_name.strip():

            st.error(
                "Last Name is required."
            )

            return

        if not email.strip():

            st.error(
                "Email is required."
            )

            return

        if not mobile_no.strip():

            st.error(
                "Mobile Number is required."
            )

            return

        # -------------------------------------------------
        # MOBILE VALIDATION
        # -------------------------------------------------

        if not mobile_no.isdigit():

            st.error(
                "Mobile number must contain digits only."
            )

            return

        if len(mobile_no) != 10:

            st.error(
                "Mobile number must contain exactly 10 digits."
            )

            return

        # -------------------------------------------------
        # AGE VALIDATION
        # -------------------------------------------------

        today = date.today()

        eighteen_years_ago = date(
            today.year - 18,
            today.month,
            today.day
        )

        if dob > eighteen_years_ago:

            st.error(
                "❌ Employee must be at least 18 years old."
            )

            return

        # -------------------------------------------------
        # DATABASE UPDATE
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

            update_query = """
                UPDATE employee
                SET
                    employee_code = %s,
                    first_name = %s,
                    last_name = %s,
                    gender = %s,
                    dob = %s,
                    email = %s,
                    mobile_no = %s,
                    department_id = %s,
                    designation_id = %s,
                    hire_date = %s,
                    salary = %s,
                    status = %s
                WHERE employee_id = %s
            """

            update_values = (
                employee_code.strip(),
                first_name.strip(),
                last_name.strip(),
                gender,
                dob,
                email.strip(),
                mobile_no.strip(),
                department_id,
                designation_id,
                hire_date,
                salary,
                status,
                selected_employee_id
            )

            cursor.execute(
                update_query,
                update_values
            )

            connection.commit()

            st.success(
                "✅ Employee updated successfully."
            )

            st.session_state.employee_action = None

            st.rerun()

        except Exception as e:

            if connection:

                connection.rollback()

            st.error(
                f"❌ Unable to update employee: {e}"
            )

        finally:

            if cursor:

                cursor.close()

            if connection:

                connection.close()


# =========================================================
# DELETE EMPLOYEE
# =========================================================

def show_delete_employee_form():

    st.subheader("❌ Delete Employee")

    employees = get_employee_records()

    if not employees:

        st.info(
            "No employees available for deletion."
        )

        return

    # =====================================================
    # EMPLOYEE DROPDOWN
    # =====================================================

    employee_options = {}

    for employee in employees:

        label = (
            f'{employee["employee_id"]} - '
            f'{employee["employee_code"]} - '
            f'{employee["first_name"]} '
            f'{employee["last_name"]} '
            f'({employee["status"]})'
        )

        employee_options[label] = employee["employee_id"]

    selected_employee = st.selectbox(
        "Select Employee to Delete *",
        list(employee_options.keys()),
        key="delete_employee_select"
    )

    selected_employee_id = employee_options[
        selected_employee
    ]

    # =====================================================
    # FIND EMPLOYEE
    # =====================================================

    employee = next(
        (
            emp
            for emp in employees
            if emp["employee_id"] == selected_employee_id
        ),
        None
    )

    if employee is None:

        st.error(
            "Selected employee could not be found."
        )

        return

    st.divider()

    # =====================================================
    # EMPLOYEE DETAILS
    # =====================================================

    st.markdown(
        "### 👤 Employee Details"
    )

    col1, col2 = st.columns(2)

    with col1:

        st.write(
            f'**Employee ID:** '
            f'{employee["employee_id"]}'
        )

        st.write(
            f'**Employee Code:** '
            f'{employee["employee_code"]}'
        )

        st.write(
            f'**Name:** '
            f'{employee["first_name"]} '
            f'{employee["last_name"]}'
        )

        st.write(
            f'**Gender:** '
            f'{employee["gender"] or ""}'
        )

        st.write(
            f'**Date of Birth:** '
            f'{employee["dob"] or ""}'
        )

        st.write(
            f'**Email:** '
            f'{employee["email"] or ""}'
        )

    with col2:

        st.write(
            f'**Mobile:** '
            f'{employee["mobile_no"] or ""}'
        )

        st.write(
            f'**Department ID:** '
            f'{employee["department_id"] or ""}'
        )

        st.write(
            f'**Designation ID:** '
            f'{employee["designation_id"] or ""}'
        )

        st.write(
            f'**Hire Date:** '
            f'{employee["hire_date"] or ""}'
        )

        st.write(
            f'**Salary:** '
            f'{employee["salary"] or ""}'
        )

        # -------------------------------------------------
        # STATUS COLOR
        # -------------------------------------------------

        status = str(
            employee["status"] or ""
        ).strip().lower()

        if status == "active":

            st.success(
                f'🟢 Status: {employee["status"]}'
            )

        elif status == "inactive":

            st.warning(
                f'🟡 Status: {employee["status"]}'
            )

        elif status in ["resigned", "regined"]:

            st.error(
                f'🔴 Status: {employee["status"]}'
            )

        else:

            st.info(
                f'Status: {employee["status"]}'
            )

    st.divider()

    # =====================================================
    # DATABASE TRIGGER WARNING
    # =====================================================

    st.warning(
        "⚠️ Important: The database triggers will "
        "perform the final validation before deletion."
    )

    st.caption(
        "For example, an active employee or an employee "
        "with protected payroll/training records may "
        "not be allowed to be deleted."
    )

    # =====================================================
    # CONFIRMATION
    # =====================================================

    confirm_delete = st.checkbox(
        "I understand that I am trying to delete this employee.",
        key="confirm_employee_delete"
    )

    # =====================================================
    # DELETE BUTTON
    # =====================================================

    delete_button = st.button(
        "🗑️ Delete Employee",
        type="primary",
        disabled=not confirm_delete,
        use_container_width=True,
        key="execute_employee_delete"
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

            delete_query = """
                DELETE FROM employee
                WHERE employee_id = %s
            """

            cursor.execute(
                delete_query,
                (selected_employee_id,)
            )

            connection.commit()

            st.success(
                f'✅ Employee '
                f'{employee["employee_code"]} '
                f'was deleted successfully.'
            )

            st.session_state.employee_action = None

            st.rerun()

        except Exception as e:

            if connection:

                connection.rollback()

            st.error(
                "❌ Employee could not be deleted."
            )

            st.error(
                str(e)
            )

        finally:

            if cursor:

                cursor.close()

            if connection:

                connection.close()


# =========================================================
# DATABASE - GET EMPLOYEES
# =========================================================

def get_employee_records():

    connection = None
    cursor = None

    try:

        connection = get_connection()

        if connection is None:

            return []

        cursor = connection.cursor(
            dictionary=True
        )

        query = """
            SELECT
                employee_id,
                employee_code,
                first_name,
                last_name,
                gender,
                dob,
                email,
                mobile_no,
                department_id,
                designation_id,
                hire_date,
                salary,
                status
            FROM employee
            ORDER BY employee_id
        """

        cursor.execute(query)

        employees = cursor.fetchall()

        return employees

    except Exception as e:

        st.error(
            f"Unable to fetch employee records: {e}"
        )

        return []

    finally:

        if cursor:

            cursor.close()

        if connection:

            connection.close()


# =========================================================
# DELETED EMPLOYEE BACKUP / HISTORY
# =========================================================

def get_deleted_employee_records():

    connection = None
    cursor = None

    try:

        connection = get_connection()

        if connection is None:

            return []

        cursor = connection.cursor(
            dictionary=True
        )

        query = """
            SELECT
                back_up_id,
                employee_id,
                employee_code,
                first_name,
                last_name,
                gender,
                dob,
                email,
                mobile_no,
                department_id,
                designation_id,
                hire_date,
                salary,
                status,
                created_at,
                updated_at
            FROM deleted_employee_backup
            ORDER BY back_up_id DESC
        """

        cursor.execute(query)

        return cursor.fetchall()

    except Exception as e:

        st.error(
            f"Unable to load deleted employee history: {e}"
        )

        return []

    finally:

        if cursor:

            cursor.close()

        if connection:

            connection.close()


# =========================================================
# SHOW DELETED EMPLOYEE HISTORY
# =========================================================

def show_deleted_employee_history():

    st.subheader("🗑️ Deleted Employee History")

    deleted_employees = get_deleted_employee_records()

    # -----------------------------------------------------
    # NO RECORDS
    # -----------------------------------------------------

    if not deleted_employees:

        st.info(
            "No deleted employee records found."
        )

        return

    # -----------------------------------------------------
    # SEARCH
    # -----------------------------------------------------

    search_text = st.text_input(
        "🔎 Search Deleted Employee",
        placeholder=(
            "Search by ID, code, name, email or mobile..."
        ),
        key="deleted_employee_search"
    )

    # -----------------------------------------------------
    # FILTER
    # -----------------------------------------------------

    if search_text:

        search_text = search_text.lower().strip()

        deleted_employees = [

            employee

            for employee in deleted_employees

            if (

                search_text in str(
                    employee["employee_id"] or ""
                ).lower()

                or

                search_text in str(
                    employee["employee_code"] or ""
                ).lower()

                or

                search_text in str(
                    employee["first_name"] or ""
                ).lower()

                or

                search_text in str(
                    employee["last_name"] or ""
                ).lower()

                or

                search_text in str(
                    employee["email"] or ""
                ).lower()

                or

                search_text in str(
                    employee["mobile_no"] or ""
                ).lower()
            )
        ]

    # -----------------------------------------------------
    # DISPLAY DATA
    # -----------------------------------------------------

    display_data = []

    for employee in deleted_employees:

        display_data.append({

            "Backup ID":
                employee["back_up_id"],

            "Employee ID":
                employee["employee_id"],

            "Employee Code":
                employee["employee_code"] or "",

            "First Name":
                employee["first_name"] or "",

            "Last Name":
                employee["last_name"] or "",

            "Gender":
                employee["gender"] or "",

            "DOB":
                employee["dob"] or "",

            "Email":
                employee["email"] or "",

            "Mobile":
                employee["mobile_no"] or "",

            "Department ID":
                employee["department_id"] or "",

            "Designation ID":
                employee["designation_id"] or "",

            "Hire Date":
                employee["hire_date"] or "",

            "Salary":
                employee["salary"] or "",

            "Status":
                employee["status"] or "",

            "Created At":
                employee["created_at"] or "",

            "Updated At":
                employee["updated_at"] or ""
        })

    # -----------------------------------------------------
    # SHOW TABLE
    # -----------------------------------------------------

    if display_data:

        df = pd.DataFrame(display_data)

        # =================================================
        # STATUS COLORS
        # =================================================

        def deleted_status_color(value):

            value = str(value).strip().lower()

            # ACTIVE = GREEN
            if value == "active":

                return (
                    "background-color: #d1fae5;"
                    "color: #166534;"
                    "font-weight: 700;"
                )

            # INACTIVE = YELLOW
            elif value == "inactive":

                return (
                    "background-color: #fef3c7;"
                    "color: #92400e;"
                    "font-weight: 700;"
                )

            # RESIGNED / REGINED = RED
            elif value in [
                "resigned",
                "regined"
            ]:

                return (
                    "background-color: #fee2e2;"
                    "color: #991b1b;"
                    "font-weight: 700;"
                )

            return ""

        # =================================================
        # APPLY STATUS COLOR
        # =================================================

        styled_df = df.style.map(
            deleted_status_color,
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

    else:

        st.warning(
            "No deleted employee found for your search."
        )


# =========================================================
# EMPLOYEE RECORDS
# =========================================================

def show_employee_records():

    st.subheader("Employee Records")

    try:

        employees = get_employee_records()

        if not employees:

            st.info(
                "No employee records found."
            )

            return

        # =================================================
        # SEARCH
        # =================================================

        search_text = st.text_input(
            "🔎 Search Employee",
            placeholder=(
                "Search by ID, code, name, email or mobile..."
            ),
            key="employee_search"
        )

        # =================================================
        # FILTER
        # =================================================

        if search_text:

            search_text = search_text.lower().strip()

            employees = [

                employee

                for employee in employees

                if (

                    search_text in str(
                        employee["employee_id"]
                    ).lower()

                    or

                    search_text in str(
                        employee["employee_code"] or ""
                    ).lower()

                    or

                    search_text in str(
                        employee["first_name"] or ""
                    ).lower()

                    or

                    search_text in str(
                        employee["last_name"] or ""
                    ).lower()

                    or

                    search_text in str(
                        employee["email"] or ""
                    ).lower()

                    or

                    search_text in str(
                        employee["mobile_no"] or ""
                    ).lower()
                )
            ]

        # =================================================
        # DISPLAY DATA
        # =================================================

        display_data = []

        for employee in employees:

            display_data.append({

                "ID":
                    employee["employee_id"],

                "Employee Code":
                    employee["employee_code"],

                "First Name":
                    employee["first_name"],

                "Last Name":
                    employee["last_name"],

                "Gender":
                    employee["gender"] or "",

                "DOB":
                    employee["dob"] or "",

                "Email":
                    employee["email"] or "",

                "Mobile":
                    employee["mobile_no"] or "",

                "Department ID":
                    employee["department_id"] or "",

                "Designation ID":
                    employee["designation_id"] or "",

                "Hire Date":
                    employee["hire_date"] or "",

                "Salary":
                    employee["salary"] or "",

                "Status":
                    employee["status"] or ""
            })

        # =================================================
        # STATUS COLORS
        # =================================================

        if display_data:

            df = pd.DataFrame(display_data)

            def status_color(value):

                value = str(
                    value
                ).strip().lower()

                if value == "active":

                    return (
                        "background-color: #d1fae5;"
                        "color: #166534;"
                        "font-weight: 700;"
                    )

                elif value == "inactive":

                    return (
                        "background-color: #fef3c7;"
                        "color: #92400e;"
                        "font-weight: 700;"
                    )

                elif value in [
                    "resigned",
                    "regined"
                ]:

                    return (
                        "background-color: #fee2e2;"
                        "color: #991b1b;"
                        "font-weight: 700;"
                    )

                return ""

            styled_df = df.style.map(
                status_color,
                subset=["Status"]
            )

            st.dataframe(
                styled_df,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.warning(
                "No employee found for your search."
            )

    except Exception as e:

        st.error(
            f"Unable to load employee records: {e}"
        )