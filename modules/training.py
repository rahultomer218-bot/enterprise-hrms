import streamlit as st
import pandas as pd
from datetime import datetime
import mysql.connector


def show_training_module(db_connection):

    st.markdown("## 🎓 Training Management")
    st.caption("Employee Training, Progress & Certification")

    # =============================================================
    # SESSION STATE
    # =============================================================

    if "training_tab" not in st.session_state:
        st.session_state.training_tab = "Records"

    # =============================================================
    # ACTION TOOLBAR
    # =============================================================

    col1, col2, col3, col4, col5, col6, col7 = st.columns(7)

    with col1:
        if st.button(
            "➕ Add Training",
            use_container_width=True,
            key="toolbar_add_training"
        ):
            st.session_state.training_tab = "Add"
            st.rerun()

    with col2:
        if st.button(
            "✏️ Update Training",
            use_container_width=True,
            key="toolbar_update_training"
        ):
            st.session_state.training_tab = "Update"
            st.rerun()

    with col3:
        if st.button(
            "❌ Delete Training",
            use_container_width=True,
            key="toolbar_delete_training"
        ):
            st.session_state.training_tab = "Delete"
            st.rerun()

    with col4:
        if st.button(
            "📋 Training Records",
            use_container_width=True,
            key="toolbar_records_training"
        ):
            st.session_state.training_tab = "Records"
            st.rerun()

    with col5:
        if st.button(
            "📜 History Logs",
            use_container_width=True,
            key="toolbar_history_training"
        ):
            st.session_state.training_tab = "History"
            st.rerun()

    with col6:
        if st.button(
            "🎓 Certificates",
            use_container_width=True,
            key="toolbar_certificates_training"
        ):
            st.session_state.training_tab = "Certificates"
            st.rerun()

    with col7:
        if st.button(
            "🔄 Refresh",
            use_container_width=True,
            key="toolbar_refresh_training"
        ):
            st.rerun()

    st.markdown("---")

    # =============================================================
    # TAB 1: TRAINING RECORDS
    # =============================================================

    if st.session_state.training_tab == "Records":

        st.subheader("📋 Training Records")

        search_query = st.text_input(
            "🔍 Search Training Records",
            placeholder=(
                "Search by Employee ID, Employee Name, "
                "Training Name, Trainer, Type or Status..."
            ),
            key="training_records_search"
        )

        training_data = []
        cursor = None

        try:

            cursor = db_connection.cursor(dictionary=True)

            query = """
                SELECT
                    et.enrollment_id,
                    et.employee_id,

                    CONCAT(
                        COALESCE(e.first_name, ''),
                        ' ',
                        COALESCE(e.last_name, '')
                    ) AS employee_name,

                    et.training_id,

                    tp.training_name,
                    tp.training_type,
                    tp.trainer_name,
                    tp.duration_days,
                    tp.location,
                    tp.start_date,
                    tp.end_date,
                    tp.status AS training_status,

                    et.enrollment_date,
                    et.completion_status,
                    et.score,
                    et.certificate_status,
                    et.completed_date,
                    et.remarks

                FROM employee_training et

                LEFT JOIN employee e
                    ON et.employee_id = e.employee_id

                LEFT JOIN training_program tp
                    ON et.training_id = tp.training_id

                ORDER BY et.enrollment_id DESC
            """

            cursor.execute(query)
            training_data = cursor.fetchall()

        except mysql.connector.Error as err:

            st.error(f"Database Error: {err}")

        finally:

            if cursor is not None:
                cursor.close()

        if training_data:

            df = pd.DataFrame(training_data)

            if search_query:

                search_query = search_query.strip()

                searchable_columns = [
                    "employee_id",
                    "employee_name",
                    "training_name",
                    "training_type",
                    "trainer_name",
                    "location",
                    "completion_status",
                    "certificate_status"
                ]

                mask = pd.Series(
                    False,
                    index=df.index
                )

                for column in searchable_columns:

                    if column in df.columns:

                        mask = (
                            mask
                            |
                            df[column]
                            .astype(str)
                            .str.contains(
                                search_query,
                                case=False,
                                na=False
                            )
                        )

                df = df[mask]

            if not df.empty:

                st.dataframe(
                    df,
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.info(
                    "No training records matched your search."
                )

        else:

            st.info(
                "No employee training records are available."
            )

    # =============================================================
    # TAB 2: ADD TRAINING
    # =============================================================

    elif st.session_state.training_tab == "Add":

        st.subheader("➕ Add Employee Training")
        st.caption(
            "Enroll an employee into an available training program."
        )

        # =========================================================
        # LOAD EMPLOYEES
        # =========================================================

        employees = []

        try:

            cursor = db_connection.cursor(dictionary=True)

            cursor.execute("""
                SELECT
                    employee_id,
                    first_name,
                    last_name
                FROM employee
                ORDER BY employee_id
            """)

            employees = cursor.fetchall()
            cursor.close()

        except mysql.connector.Error as err:

            st.error(
                f"Database Error while loading employees: {err}"
            )

        # =========================================================
        # LOAD TRAINING PROGRAMS
        #
        # ACTUAL DATABASE COLUMNS:
        #
        # training_type
        # trainer_name
        # duration_days
        # location
        # =========================================================

        training_programs = []

        try:

            cursor = db_connection.cursor(dictionary=True)

            cursor.execute("""
                SELECT
                    training_id,
                    training_name,
                    training_type,
                    trainer_name,
                    duration_days,
                    start_date,
                    end_date,
                    location,
                    max_participants,
                    status
                FROM training_program
                WHERE status IN (
                    'Scheduled',
                    'Ongoing',
                    'In Process'
                )
                ORDER BY training_id DESC
            """)

            training_programs = cursor.fetchall()
            cursor.close()

        except mysql.connector.Error as err:

            st.error(
                f"Database Error while loading training programs: {err}"
            )

        # =========================================================
        # CHECK DATA
        # =========================================================

        if not employees:

            st.warning(
                "⚠️ No employees are available."
            )

        elif not training_programs:

            st.warning(
                "⚠️ No Scheduled, Ongoing or In Process "
                "training programs are available."
            )

        else:

            employee_options = {
                f"{emp['employee_id']} - "
                f"{emp['first_name']} {emp['last_name']}":
                emp["employee_id"]
                for emp in employees
            }

            training_options = {
                f"{training['training_id']} - "
                f"{training['training_name']}":
                training["training_id"]
                for training in training_programs
            }

            # =====================================================
            # FORM
            # =====================================================

            with st.form(
                key="employee_training_add_form",
                clear_on_submit=False
            ):

                st.markdown(
                    "### 🎓 Employee Training Enrollment"
                )

                # =================================================
                # EMPLOYEE / TRAINING
                # =================================================

                col1, col2 = st.columns(2)

                with col1:

                    selected_employee = st.selectbox(
                        "Employee",
                        list(employee_options.keys()),
                        key="add_training_employee"
                    )

                    employee_id = employee_options[
                        selected_employee
                    ]

                with col2:

                    selected_training = st.selectbox(
                        "Training Program",
                        list(training_options.keys()),
                        key="add_training_program"
                    )

                    training_id = training_options[
                        selected_training
                    ]

                # =================================================
                # GET SELECTED PROGRAM
                # =================================================

                selected_program = next(
                    (
                        training
                        for training in training_programs
                        if training["training_id"] == training_id
                    ),
                    None
                )

                # =================================================
                # TRAINING INFORMATION
                # =================================================

                if selected_program:

                    st.markdown(
                        "### 📚 Training Program Information"
                    )

                    info1, info2 = st.columns(2)

                    # =================================================
                    # TRAINING TYPE
                    # =================================================

                    with info1:

                        training_type_value = (
                            selected_program["training_type"]
                            if selected_program["training_type"]
                            is not None
                            else ""
                        )

                        st.text_input(
                            "Training Type",
                            value=str(
                                training_type_value
                            ),
                            disabled=True,
                            key="add_training_type"
                        )

                    # =================================================
                    # TRAINER
                    # =================================================

                    with info2:

                        trainer_value = (
                            selected_program["trainer_name"]
                            if selected_program["trainer_name"]
                            is not None
                            else ""
                        )

                        st.text_input(
                            "Trainer",
                            value=str(
                                trainer_value
                            ),
                            disabled=True,
                            key="add_training_trainer"
                        )

                    info3, info4 = st.columns(2)

                    # =================================================
                    # DURATION
                    # =================================================

                    with info3:

                        duration_value = (
                            selected_program["duration_days"]
                        )

                        if duration_value is not None:

                            duration_text = (
                                f"{duration_value} Days"
                            )

                        else:

                            duration_text = ""

                        st.text_input(
                            "Training Duration",
                            value=duration_text,
                            disabled=True,
                            key="add_training_duration"
                        )

                    # =================================================
                    # LOCATION
                    # =================================================

                    with info4:

                        location_value = (
                            selected_program["location"]
                        )

                        if (
                            location_value is not None
                            and str(location_value).strip()
                        ):

                            location_text = str(
                                location_value
                            )

                        else:

                            location_text = "Not Specified"

                        st.text_input(
                            "Training Location",
                            value=location_text,
                            disabled=True,
                            key="add_training_location"
                        )

                    # =================================================
                    # SCHEDULE
                    # =================================================

                    st.markdown("### 📅 Training Schedule")

                    schedule1, schedule2, schedule3 = st.columns(3)

                    with schedule1:

                        st.text_input(
                            "Start Date",
                            value=str(
                                selected_program["start_date"]
                            ),
                            disabled=True,
                            key="add_training_start_date"
                        )

                    with schedule2:

                        st.text_input(
                            "End Date",
                            value=str(
                                selected_program["end_date"]
                            ),
                            disabled=True,
                            key="add_training_end_date"
                        )

                    with schedule3:

                        st.text_input(
                            "Maximum Participants",
                            value=str(
                                selected_program["max_participants"]
                            ),
                            disabled=True,
                            key="add_training_capacity"
                        )

                # =================================================
                # ENROLLMENT DETAILS
                # =================================================

                st.markdown("### 📝 Enrollment Details")

                detail1, detail2 = st.columns(2)

                with detail1:

                    enrollment_date = st.date_input(
                        "Enrollment Date",
                        value=datetime.now().date(),
                        key="add_training_enrollment_date"
                    )

                    completion_status = st.selectbox(
                        "Completion Status",
                        [
                            "Not Started",
                            "In Progress",
                            "Completed",
                            "Failed"
                        ],
                        index=0,
                        key="add_training_completion_status"
                    )

                with detail2:

                    score = st.number_input(
                        "Score",
                        min_value=0.0,
                        max_value=100.0,
                        value=0.0,
                        step=0.01,
                        key="add_training_score"
                    )

                    certificate_status = st.selectbox(
                        "Certificate Status",
                        [
                            "Not Issued",
                            "Issued"
                        ],
                        index=0,
                        key="add_training_certificate_status"
                    )

                # =================================================
                # COMPLETED DATE
                # =================================================

                completed_date = st.date_input(
                    "Completed Date",
                    value=None,
                    key="add_training_completed_date"
                )

                # =================================================
                # REMARKS
                # =================================================

                remarks = st.text_area(
                    "Remarks",
                    placeholder="Enter training remarks...",
                    key="add_training_remarks"
                )

                # =================================================
                # SAVE BUTTON
                # =================================================

                save_training = st.form_submit_button(
                    "➕ Save Training Enrollment",
                    type="primary",
                    use_container_width=True
                )

            # =====================================================
            # SAVE PROCESS
            # =====================================================

            if save_training:

                try:

                    today = datetime.now().date()

                    # =================================================
                    # ENROLLMENT DATE
                    # =================================================

                    if enrollment_date > today:

                        st.error(
                            "❌ Enrollment Date cannot be "
                            "in the future."
                        )

                        st.stop()

                    # =================================================
                    # COMPLETED DATE
                    # =================================================

                    if completed_date is not None:

                        if completed_date < enrollment_date:

                            st.error(
                                "❌ Completed Date cannot be "
                                "earlier than Enrollment Date."
                            )

                            st.stop()

                        if completed_date > today:

                            st.error(
                                "❌ Completed Date cannot be "
                                "in the future."
                            )

                            st.stop()

                    # =================================================
                    # COMPLETED STATUS
                    # =================================================

                    if (
                        completion_status == "Completed"
                        and completed_date is None
                    ):

                        st.error(
                            "❌ Completed Date is required "
                            "when Completion Status is Completed."
                        )

                        st.stop()

                    # =================================================
                    # CERTIFICATE VALIDATION
                    # =================================================

                    if (
                        certificate_status == "Issued"
                        and completion_status != "Completed"
                    ):

                        st.error(
                            "❌ Certificate can only be issued "
                            "when Completion Status is Completed."
                        )

                        st.stop()

                    # =================================================
                    # SCORE
                    # =================================================

                    if score < 0 or score > 100:

                        st.error(
                            "❌ Score must be between 0 and 100."
                        )

                        st.stop()

                    # =================================================
                    # RE-CHECK TRAINING PROGRAM
                    # =================================================

                    cursor = db_connection.cursor(
                        dictionary=True
                    )

                    cursor.execute(
                        """
                        SELECT
                            training_id,
                            training_name,
                            training_type,
                            trainer_name,
                            duration_days,
                            start_date,
                            end_date,
                            location,
                            max_participants,
                            status
                        FROM training_program
                        WHERE training_id = %s
                        """,
                        (training_id,)
                    )

                    current_training = cursor.fetchone()

                    cursor.close()

                    if not current_training:

                        st.error(
                            "❌ Selected training program "
                            "does not exist."
                        )

                        st.stop()

                    # =================================================
                    # STATUS CHECK
                    # =================================================

                    if current_training["status"] not in [
                        "Scheduled",
                        "Ongoing",
                        "In Process"
                    ]:

                        st.error(
                            "❌ This training program is not "
                            "available for enrollment."
                        )

                        st.stop()

                    # =================================================
                    # DUPLICATE CHECK
                    # =================================================

                    cursor = db_connection.cursor()

                    cursor.execute(
                        """
                        SELECT enrollment_id
                        FROM employee_training
                        WHERE employee_id = %s
                        AND training_id = %s
                        LIMIT 1
                        """,
                        (
                            employee_id,
                            training_id
                        )
                    )

                    duplicate = cursor.fetchone()

                    cursor.close()

                    if duplicate:

                        st.error(
                            "❌ This employee is already enrolled "
                            "in this training program."
                        )

                        st.stop()

                    # =================================================
                    # CAPACITY CHECK
                    # =================================================

                    cursor = db_connection.cursor()

                    cursor.execute(
                        """
                        SELECT COUNT(*)
                        FROM employee_training
                        WHERE training_id = %s
                        AND completion_status IN (
                            'Not Started',
                            'In Progress'
                        )
                        """,
                        (training_id,)
                    )

                    current_participants = (
                        cursor.fetchone()[0]
                    )

                    cursor.close()

                    max_participants = (
                        current_training["max_participants"]
                    )

                    if (
                        max_participants is not None
                        and current_participants
                        >= max_participants
                    ):

                        st.error(
                            f"❌ Training capacity is full. "
                            f"Maximum Participants: "
                            f"{max_participants}"
                        )

                        st.stop()

                    # =================================================
                    # INSERT EMPLOYEE TRAINING
                    # =================================================

                    cursor = db_connection.cursor()

                    cursor.execute(
                        """
                        INSERT INTO employee_training
                        (
                            employee_id,
                            training_id,
                            enrollment_date,
                            completion_status,
                            score,
                            certificate_status,
                            completed_date,
                            remarks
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
                            %s
                        )
                        """,
                        (
                            employee_id,
                            training_id,
                            enrollment_date,
                            completion_status,
                            score,
                            certificate_status,
                            completed_date,
                            (
                                remarks.strip()
                                if remarks
                                and remarks.strip()
                                else None
                            )
                        )
                    )

                    enrollment_id = cursor.lastrowid

                    db_connection.commit()

                    cursor.close()

                    st.success(
                        f"✅ Training Enrollment "
                        f"#{enrollment_id} created successfully."
                    )

                    st.balloons()

                    st.rerun()

                except mysql.connector.Error as err:

                    try:
                        db_connection.rollback()
                    except:
                        pass

                    st.error(
                        f"❌ Database Error: {err}"
                    )

                except Exception as err:

                    try:
                        db_connection.rollback()
                    except:
                        pass

                    st.error(
                        f"❌ Unexpected Error: {err}"
                    )

    # =============================================================
    # TAB 3: UPDATE TRAINING
    # =============================================================

    elif st.session_state.training_tab == "Update":

        st.subheader("✏️ Update Employee Training")

        records = []

        try:

            cursor = db_connection.cursor(dictionary=True)

            cursor.execute("""
                SELECT
                    et.enrollment_id,
                    et.employee_id,
                    et.training_id,

                    CONCAT(
                        COALESCE(e.first_name, ''),
                        ' ',
                        COALESCE(e.last_name, '')
                    ) AS employee_name,

                    tp.training_name,
                    tp.training_type,
                    tp.trainer_name,
                    tp.duration_days,
                    tp.location,

                    et.enrollment_date,
                    et.completion_status,
                    et.score,
                    et.certificate_status,
                    et.completed_date,
                    et.remarks

                FROM employee_training et

                LEFT JOIN employee e
                    ON et.employee_id = e.employee_id

                LEFT JOIN training_program tp
                    ON et.training_id = tp.training_id

                ORDER BY et.enrollment_id DESC
            """)

            records = cursor.fetchall()
            cursor.close()

        except mysql.connector.Error as err:

            st.error(f"Database Error: {err}")

        if records:

            record_options = {
                f"#{r['enrollment_id']} | "
                f"{r['employee_name']} | "
                f"{r['training_name']}":
                r["enrollment_id"]
                for r in records
            }

            selected_record = st.selectbox(
                "Select Training Enrollment",
                list(record_options.keys()),
                key="update_training_record"
            )

            enrollment_id = record_options[
                selected_record
            ]

            selected = next(
                r
                for r in records
                if r["enrollment_id"] == enrollment_id
            )

            with st.form(
                key="update_training_form"
            ):

                st.text_input(
                    "Employee",
                    value=(
                        f"{selected['employee_id']} - "
                        f"{selected['employee_name']}"
                    ),
                    disabled=True
                )

                st.text_input(
                    "Training Program",
                    value=str(
                        selected["training_name"]
                    ),
                    disabled=True
                )

                info1, info2 = st.columns(2)

                with info1:

                    st.text_input(
                        "Training Type",
                        value=str(
                            selected["training_type"] or ""
                        ),
                        disabled=True
                    )

                    st.text_input(
                        "Trainer",
                        value=str(
                            selected["trainer_name"] or ""
                        ),
                        disabled=True
                    )

                with info2:

                    st.text_input(
                        "Training Duration",
                        value=(
                            f"{selected['duration_days']} Days"
                            if selected["duration_days"]
                            is not None
                            else ""
                        ),
                        disabled=True
                    )

                    st.text_input(
                        "Training Location",
                        value=str(
                            selected["location"] or
                            "Not Specified"
                        ),
                        disabled=True
                    )

                completion_status = st.selectbox(
                    "Completion Status",
                    [
                        "Not Started",
                        "In Progress",
                        "Completed",
                        "Failed"
                    ],
                    index=[
                        "Not Started",
                        "In Progress",
                        "Completed",
                        "Failed"
                    ].index(
                        selected["completion_status"]
                    )
                )

                score = st.number_input(
                    "Score",
                    min_value=0.0,
                    max_value=100.0,
                    value=float(
                        selected["score"]
                        if selected["score"] is not None
                        else 0
                    ),
                    step=0.01
                )

                certificate_status = st.selectbox(
                    "Certificate Status",
                    [
                        "Not Issued",
                        "Issued"
                    ],
                    index=[
                        "Not Issued",
                        "Issued"
                    ].index(
                        selected["certificate_status"]
                    )
                )

                completed_date = st.date_input(
                    "Completed Date",
                    value=selected["completed_date"]
                )

                remarks = st.text_area(
                    "Remarks",
                    value=selected["remarks"] or ""
                )

                update_button = st.form_submit_button(
                    "💾 Update Training",
                    type="primary",
                    use_container_width=True
                )

            if update_button:

                try:

                    if (
                        completion_status == "Completed"
                        and completed_date is None
                    ):

                        st.error(
                            "❌ Completed Date is required."
                        )

                        st.stop()

                    if (
                        certificate_status == "Issued"
                        and completion_status != "Completed"
                    ):

                        st.error(
                            "❌ Certificate can only be issued "
                            "for Completed training."
                        )

                        st.stop()

                    cursor = db_connection.cursor()

                    cursor.execute(
                        """
                        UPDATE employee_training
                        SET
                            completion_status = %s,
                            score = %s,
                            certificate_status = %s,
                            completed_date = %s,
                            remarks = %s
                        WHERE enrollment_id = %s
                        """,
                        (
                            completion_status,
                            score,
                            certificate_status,
                            completed_date,
                            (
                                remarks.strip()
                                if remarks.strip()
                                else None
                            ),
                            enrollment_id
                        )
                    )

                    db_connection.commit()
                    cursor.close()

                    st.success(
                        "✅ Training record updated successfully."
                    )

                    st.rerun()

                except mysql.connector.Error as err:

                    db_connection.rollback()

                    st.error(
                        f"❌ Database Error: {err}"
                    )

        else:

            st.info(
                "No training records available for update."
            )

    # =============================================================
    # TAB 4: DELETE TRAINING
    # =============================================================

    elif st.session_state.training_tab == "Delete":

        st.subheader("❌ Delete Employee Training")

        records = []

        try:

            cursor = db_connection.cursor(dictionary=True)

            cursor.execute("""
                SELECT
                    et.enrollment_id,
                    et.employee_id,

                    CONCAT(
                        COALESCE(e.first_name, ''),
                        ' ',
                        COALESCE(e.last_name, '')
                    ) AS employee_name,

                    et.training_id,
                    tp.training_name,
                    et.completion_status,
                    et.certificate_status

                FROM employee_training et

                LEFT JOIN employee e
                    ON et.employee_id = e.employee_id

                LEFT JOIN training_program tp
                    ON et.training_id = tp.training_id

                ORDER BY et.enrollment_id DESC
            """)

            records = cursor.fetchall()
            cursor.close()

        except mysql.connector.Error as err:

            st.error(f"Database Error: {err}")

        if records:

            delete_options = {
                f"#{r['enrollment_id']} | "
                f"{r['employee_name']} | "
                f"{r['training_name']}":
                r["enrollment_id"]
                for r in records
            }

            selected_delete = st.selectbox(
                "Select Training Enrollment",
                list(delete_options.keys()),
                key="delete_training_record"
            )

            enrollment_id = delete_options[
                selected_delete
            ]

            selected = next(
                r
                for r in records
                if r["enrollment_id"] == enrollment_id
            )

            st.warning(
                f"Employee: {selected['employee_name']}\n\n"
                f"Training: {selected['training_name']}\n\n"
                f"Status: {selected['completion_status']}"
            )

            confirm_delete = st.checkbox(
                "I confirm that I want to delete this training enrollment.",
                key="confirm_training_delete"
            )

            if st.button(
                "❌ Delete Training Enrollment",
                type="primary",
                use_container_width=True,
                key="delete_training_button"
            ):

                if not confirm_delete:

                    st.error(
                        "Please confirm deletion first."
                    )

                elif (
                    selected["certificate_status"]
                    == "Issued"
                ):

                    st.error(
                        "❌ Training with an issued certificate "
                        "cannot be deleted."
                    )

                elif (
                    selected["completion_status"]
                    == "Completed"
                ):

                    st.error(
                        "❌ Completed training cannot be deleted."
                    )

                else:

                    try:

                        cursor = db_connection.cursor()

                        cursor.execute(
                            """
                            DELETE FROM employee_training
                            WHERE enrollment_id = %s
                            """,
                            (enrollment_id,)
                        )

                        db_connection.commit()
                        cursor.close()

                        st.success(
                            "✅ Training enrollment deleted successfully."
                        )

                        st.rerun()

                    except mysql.connector.Error as err:

                        db_connection.rollback()

                        st.error(
                            f"❌ Database Error: {err}"
                        )

        else:

            st.info(
                "No training records available for deletion."
            )

    # =============================================================
    # TAB 5: HISTORY LOGS
    # =============================================================

    elif st.session_state.training_tab == "History":

        st.subheader("📜 Training History Logs")

        history_data = []

        try:

            cursor = db_connection.cursor(dictionary=True)

            cursor.execute("""
                SELECT *
                FROM training_history
                ORDER BY action_time DESC
            """)

            history_data = cursor.fetchall()
            cursor.close()

        except mysql.connector.Error as err:

            st.warning(
                "Training history table is not available "
                "or has a different structure."
            )

        if history_data:

            st.dataframe(
                pd.DataFrame(history_data),
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info(
                "No training history logs available."
            )

    # =============================================================
    # TAB 6: CERTIFICATES
    # =============================================================

    elif st.session_state.training_tab == "Certificates":

        st.subheader("🎓 Training Certificates")

        certificate_data = []

        try:

            cursor = db_connection.cursor(dictionary=True)

            cursor.execute("""
                SELECT
                    et.enrollment_id,
                    et.employee_id,

                    CONCAT(
                        COALESCE(e.first_name, ''),
                        ' ',
                        COALESCE(e.last_name, '')
                    ) AS employee_name,

                    et.training_id,
                    tp.training_name,
                    tp.training_type,
                    tp.trainer_name,
                    tp.duration_days,
                    tp.location,
                    tp.start_date,
                    tp.end_date,

                    et.score,
                    et.completion_status,
                    et.certificate_status,
                    et.completed_date

                FROM employee_training et

                LEFT JOIN employee e
                    ON et.employee_id = e.employee_id

                LEFT JOIN training_program tp
                    ON et.training_id = tp.training_id

                WHERE et.certificate_status = 'Issued'

                ORDER BY et.enrollment_id DESC
            """)

            certificate_data = cursor.fetchall()
            cursor.close()

        except mysql.connector.Error as err:

            st.error(
                f"Database Error: {err}"
            )

        if certificate_data:

            df = pd.DataFrame(
                certificate_data
            )

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            st.success(
                f"🎓 {len(df)} issued certificate(s) found."
            )

        else:

            st.info(
                "No issued certificates are available."
            )