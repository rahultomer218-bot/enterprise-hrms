import streamlit as st
from datetime import date


# =========================================================
# CANDIDATE MODULE
# =========================================================

def show_candidate_module(db):

    st.markdown(
        '<div class="page-title">Candidate</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="page-subtitle">'
        'Candidate Management System'
        '</div>',
        unsafe_allow_html=True
    )

    # =====================================================
    # SESSION STATE
    # =====================================================

    if "candidate_action" not in st.session_state:
        st.session_state.candidate_action = "Add"

    # =====================================================
    # ACTION BUTTONS
    # =====================================================

    col1, col2, col3, col4, col5, col6 = st.columns(6)

    with col1:

        if st.button(
            "➕ Add",
            key="candidate_add_btn",
            use_container_width=True
        ):
            st.session_state.candidate_action = "Add"
            st.rerun()

    with col2:

        if st.button(
            "📋 View",
            key="candidate_view_btn",
            use_container_width=True
        ):
            st.session_state.candidate_action = "View"
            st.rerun()

    with col3:

        if st.button(
            "✏️ Update",
            key="candidate_update_btn",
            use_container_width=True
        ):
            st.session_state.candidate_action = "Update"
            st.rerun()

    with col4:

        if st.button(
            "🗑️ Delete",
            key="candidate_delete_btn",
            use_container_width=True
        ):
            st.session_state.candidate_action = "Delete"
            st.rerun()

    with col5:

        if st.button(
            "🔍 Search",
            key="candidate_search_btn",
            use_container_width=True
        ):
            st.session_state.candidate_action = "Search"
            st.rerun()

    with col6:

        if st.button(
            "📜 Logs",
            key="candidate_logs_btn",
            use_container_width=True
        ):
            st.session_state.candidate_action = "Logs"
            st.rerun()

    st.divider()

    # =====================================================
    # SELECTED ACTION
    # =====================================================

    action = st.session_state.candidate_action

    # =====================================================
    # ADD
    # =====================================================

    if action == "Add":

        show_insert_candidate(db)

    # =====================================================
    # VIEW
    # =====================================================

    elif action == "View":

        show_view_candidates(db)

    # =====================================================
    # UPDATE
    # =====================================================

    elif action == "Update":

        show_update_candidate(db)

    # =====================================================
    # DELETE
    # =====================================================

    elif action == "Delete":

        show_delete_candidate(db)

    # =====================================================
    # SEARCH
    # =====================================================

    elif action == "Search":

        show_search_candidate(db)

    # =====================================================
    # LOGS
    # =====================================================

    elif action == "Logs":

        show_candidate_logs_module(db)


# =========================================================
# INSERT CANDIDATE
# =========================================================

def show_insert_candidate(db):

    st.subheader("➕ Add New Candidate")

    cursor = db.cursor(dictionary=True)

    try:

        # -------------------------------------------------
        # GET OPEN JOB OPENINGS
        # -------------------------------------------------

        cursor.execute("""
            SELECT
                job_id,
                job_title,
                last_date_to_apply
            FROM job_openings
            WHERE LOWER(status) = 'open'
            ORDER BY job_id DESC
        """)

        jobs = cursor.fetchall()

    except Exception as e:

        st.error(
            f"❌ Job Opening Load Error: {e}"
        )

        cursor.close()
        return

    # -----------------------------------------------------
    # NO OPEN JOB
    # -----------------------------------------------------

    if not jobs:

        st.warning(
            "No open job openings are available."
        )

        cursor.close()
        return

    # -----------------------------------------------------
    # JOB OPTIONS
    # -----------------------------------------------------

    job_options = {
        f"{job['job_title']} | "
        f"Job ID: {job['job_id']} | "
        f"Last Date: {job['last_date_to_apply']}":
        job["job_id"]
        for job in jobs
    }

    selected_job = st.selectbox(
        "Job Opening *",
        list(job_options.keys()),
        key="candidate_insert_job"
    )

    selected_job_id = job_options[selected_job]

    st.divider()

    # =====================================================
    # BASIC INFORMATION
    # =====================================================

    st.markdown("### 👤 Candidate Information")

    col1, col2 = st.columns(2)

    with col1:

        first_name = st.text_input(
            "First Name *",
            key="candidate_insert_first_name"
        )

    with col2:

        last_name = st.text_input(
            "Last Name *",
            key="candidate_insert_last_name"
        )

    col3, col4 = st.columns(2)

    with col3:

        gender = st.selectbox(
            "Gender",
            ["Male", "Female", "Other"],
            key="candidate_insert_gender"
        )

    with col4:

        email = st.text_input(
            "Email *",
            placeholder="example@gmail.com",
            key="candidate_insert_email"
        )

    col5, col6 = st.columns(2)

    with col5:

        phone = st.text_input(
            "Phone *",
            max_chars=10,
            placeholder="10 digit mobile number",
            key="candidate_insert_phone"
        )

    with col6:

        experience = st.number_input(
            "Experience (Years)",
            min_value=0.0,
            step=0.1,
            format="%.1f",
            key="candidate_insert_experience"
        )

    # =====================================================
    # PROFESSIONAL INFORMATION
    # =====================================================

    st.markdown("### 💼 Professional Information")

    col7, col8 = st.columns(2)

    with col7:

        current_company = st.text_input(
            "Current Company",
            key="candidate_insert_company"
        )

    with col8:

        expected_salary = st.number_input(
            "Expected Salary *",
            min_value=0.0,
            step=1000.0,
            format="%.2f",
            key="candidate_insert_salary"
        )

    col9, col10 = st.columns(2)

    with col9:

        highest_qualification = st.text_input(
            "Highest Qualification *",
            key="candidate_insert_qualification"
        )

    with col10:

        resume_link = st.text_input(
            "Resume Link *",
            placeholder="https://...",
            key="candidate_insert_resume"
        )

    # =====================================================
    # APPLICATION INFORMATION
    # =====================================================

    st.markdown("### 📋 Application Information")

    col11, col12 = st.columns(2)

    with col11:

        applied_date = st.date_input(
            "Applied Date *",
            value=date.today(),
            max_value=date.today(),
            key="candidate_insert_applied_date"
        )

    with col12:

        status = st.selectbox(
            "Status",
            [
                "Applied",
                "Shortlisted",
                "Interview Scheduled",
                "Selected",
                "Rejected",
                "Joined"
            ],
            index=0,
            key="candidate_insert_status"
        )

    st.write("")

    # =====================================================
    # SAVE
    # =====================================================

    if st.button(
        "💾 Save Candidate",
        use_container_width=True,
        key="save_candidate_button"
    ):

        save_cursor = db.cursor()

        try:

            # -------------------------------------------------
            # UI VALIDATION
            # -------------------------------------------------

            if not first_name.strip():

                st.error("First Name is mandatory.")
                return

            if not last_name.strip():

                st.error("Last Name is mandatory.")
                return

            if not email.strip():

                st.error("Email is mandatory.")
                return

            if not phone.strip():

                st.error("Phone number is mandatory.")
                return

            if not highest_qualification.strip():

                st.error("Highest Qualification is mandatory.")
                return

            if not resume_link.strip():

                st.error("Resume Link is mandatory.")
                return

            # -------------------------------------------------
            # INSERT
            # -------------------------------------------------

            query = """
                INSERT INTO candidate
                (
                    job_id,
                    first_name,
                    last_name,
                    gender,
                    email,
                    phone,
                    experience,
                    current_company,
                    expected_salary,
                    highest_qualification,
                    resume_link,
                    applied_date,
                    status
                )
                VALUES
                (
                    %s, %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s
                )
            """

            values = (
                selected_job_id,
                first_name.strip(),
                last_name.strip(),
                gender,
                email.strip(),
                phone.strip(),
                experience,
                current_company.strip(),
                expected_salary,
                highest_qualification.strip(),
                resume_link.strip(),
                applied_date,
                status
            )

            save_cursor.execute(query, values)

            db.commit()

            candidate_id = save_cursor.lastrowid

            st.success(
                f"Candidate successfully added. Candidate ID: {candidate_id}"
            )

        except Exception as e:

            db.rollback()

            st.error(
                f"Candidate could not be added: {e}"
            )

        finally:

            save_cursor.close()


# =========================================================
# VIEW CANDIDATES
# =========================================================

def show_view_candidates(db):

    st.subheader("📋 Candidate List")

    cursor = db.cursor(dictionary=True)

    try:

        cursor.execute("""
            SELECT
                candidate_id,
                job_id,
                first_name,
                last_name,
                gender,
                email,
                phone,
                experience,
                current_company,
                expected_salary,
                highest_qualification,
                resume_link,
                applied_date,
                status
            FROM candidate
            ORDER BY candidate_id DESC
        """)

        candidates = cursor.fetchall()

        if candidates:

            st.dataframe(
                candidates,
                use_container_width=True,
                hide_index=True
            )

            st.success(
                f"{len(candidates)} candidate(s) found."
            )

        else:

            st.info(
                "No candidates are available."
            )

    except Exception as e:

        st.error(
            f"Candidate Load Error: {e}"
        )

    finally:

        cursor.close()


# =========================================================
# UPDATE CANDIDATE
# =========================================================

def show_update_candidate(db):

    st.subheader("✏️ Update Candidate")

    cursor = db.cursor(dictionary=True)

    try:

        cursor.execute("""
            SELECT *
            FROM candidate
            ORDER BY candidate_id DESC
        """)

        candidates = cursor.fetchall()

        if not candidates:

            st.info("No candidates are available.")
            return

        candidate_options = {
            f"ID: {c['candidate_id']} | "
            f"{c['first_name']} {c['last_name']} | "
            f"{c['email']}":
            c["candidate_id"]
            for c in candidates
        }

        selected_candidate = st.selectbox(
            "Select Candidate *",
            list(candidate_options.keys()),
            key="update_candidate_select"
        )

        candidate_id = candidate_options[selected_candidate]

        cursor.execute("""
            SELECT *
            FROM candidate
            WHERE candidate_id = %s
        """, (candidate_id,))

        candidate = cursor.fetchone()

        if not candidate:

            st.error("Candidate record not found.")
            return

        st.divider()

        # -------------------------------------------------
        # BASIC INFORMATION
        # -------------------------------------------------

        st.markdown("### 👤 Candidate Information")

        col1, col2 = st.columns(2)

        with col1:

            first_name = st.text_input(
                "First Name *",
                value=candidate["first_name"] or "",
                key="update_first_name"
            )

        with col2:

            last_name = st.text_input(
                "Last Name *",
                value=candidate["last_name"] or "",
                key="update_last_name"
            )

        col3, col4 = st.columns(2)

        with col3:

            gender_options = [
                "Male",
                "Female",
                "Other"
            ]

            current_gender = candidate["gender"]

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

        with col4:

            email = st.text_input(
                "Email *",
                value=candidate["email"] or "",
                key="update_email"
            )

        col5, col6 = st.columns(2)

        with col5:

            phone = st.text_input(
                "Phone *",
                value=str(candidate["phone"] or ""),
                max_chars=10,
                key="update_phone"
            )

        with col6:

            experience = st.number_input(
                "Experience (Years)",
                min_value=0.0,
                value=float(candidate["experience"] or 0),
                step=0.1,
                format="%.1f",
                key="update_experience"
            )

        # -------------------------------------------------
        # PROFESSIONAL INFORMATION
        # -------------------------------------------------

        st.markdown("### 💼 Professional Information")

        col7, col8 = st.columns(2)

        with col7:

            current_company = st.text_input(
                "Current Company",
                value=candidate["current_company"] or "",
                key="update_company"
            )

        with col8:

            expected_salary = st.number_input(
                "Expected Salary *",
                min_value=0.0,
                value=float(candidate["expected_salary"] or 0),
                step=1000.0,
                format="%.2f",
                key="update_salary"
            )

        col9, col10 = st.columns(2)

        with col9:

            highest_qualification = st.text_input(
                "Highest Qualification *",
                value=candidate["highest_qualification"] or "",
                key="update_qualification"
            )

        with col10:

            resume_link = st.text_input(
                "Resume Link *",
                value=candidate["resume_link"] or "",
                key="update_resume"
            )

        # -------------------------------------------------
        # APPLICATION
        # -------------------------------------------------

        st.markdown("### 📋 Application Information")

        col11, col12 = st.columns(2)

        with col11:

            applied_date = st.date_input(
                "Applied Date *",
                value=candidate["applied_date"],
                max_value=date.today(),
                key="update_applied_date"
            )

        with col12:

            status_options = [
                "Applied",
                "Shortlisted",
                "Interview Scheduled",
                "Selected",
                "Rejected",
                "Joined"
            ]

            current_status = candidate["status"]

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

        st.write("")

        # -------------------------------------------------
        # UPDATE
        # -------------------------------------------------

        if st.button(
            "💾 Update Candidate",
            use_container_width=True,
            key="update_candidate_save_button"
        ):

            update_cursor = db.cursor()

            try:

                query = """
                    UPDATE candidate
                    SET
                        first_name = %s,
                        last_name = %s,
                        gender = %s,
                        email = %s,
                        phone = %s,
                        experience = %s,
                        current_company = %s,
                        expected_salary = %s,
                        highest_qualification = %s,
                        resume_link = %s,
                        applied_date = %s,
                        status = %s
                    WHERE candidate_id = %s
                """

                values = (
                    first_name.strip(),
                    last_name.strip(),
                    gender,
                    email.strip(),
                    phone.strip(),
                    experience,
                    current_company.strip(),
                    expected_salary,
                    highest_qualification.strip(),
                    resume_link.strip(),
                    applied_date,
                    status,
                    candidate_id
                )

                update_cursor.execute(query, values)

                db.commit()

                st.success(
                    f"Candidate ID {candidate_id} successfully updated."
                )

            except Exception as e:

                db.rollback()

                st.error(
                    f"Candidate update failed: {e}"
                )

            finally:

                update_cursor.close()

    except Exception as e:

        st.error(
            f"Candidate Update Load Error: {e}"
        )

    finally:

        cursor.close()


# =========================================================
# DELETE CANDIDATE
# =========================================================

def show_delete_candidate(db):

    st.subheader("🗑️ Delete Candidate")

    cursor = db.cursor(dictionary=True)

    try:

        cursor.execute("""
            SELECT *
            FROM candidate
            ORDER BY candidate_id DESC
        """)

        candidates = cursor.fetchall()

        if not candidates:

            st.info(
                "No candidates are available for deletion."
            )

            return

        candidate_options = {
            f"ID: {c['candidate_id']} | "
            f"{c['first_name']} {c['last_name']} | "
            f"{c['email']} | "
            f"Status: {c['status']}":
            c["candidate_id"]
            for c in candidates
        }

        selected_candidate = st.selectbox(
            "Select Candidate *",
            list(candidate_options.keys()),
            key="delete_candidate_select"
        )

        candidate_id = candidate_options[selected_candidate]

        cursor.execute("""
            SELECT *
            FROM candidate
            WHERE candidate_id = %s
        """, (candidate_id,))

        candidate = cursor.fetchone()

        if not candidate:

            st.error("Candidate record not found.")
            return

        st.divider()

        st.markdown("### 👤 Candidate Details")

        col1, col2 = st.columns(2)

        with col1:

            st.write(
                f"**Candidate ID:** {candidate['candidate_id']}"
            )

            st.write(
                f"**Name:** {candidate['first_name']} "
                f"{candidate['last_name']}"
            )

            st.write(
                f"**Email:** {candidate['email']}"
            )

            st.write(
                f"**Phone:** {candidate['phone']}"
            )

            st.write(
                f"**Gender:** {candidate['gender']}"
            )

        with col2:

            st.write(
                f"**Job ID:** {candidate['job_id']}"
            )

            st.write(
                f"**Experience:** {candidate['experience']}"
            )

            st.write(
                f"**Expected Salary:** {candidate['expected_salary']}"
            )

            st.write(
                f"**Qualification:** "
                f"{candidate['highest_qualification']}"
            )

            st.write(
                f"**Status:** {candidate['status']}"
            )

        st.divider()

        st.warning(
            "This action will permanently delete the candidate "
            "from the candidate table. The database triggers will "
            "automatically store the backup and related history."
        )

        confirm_delete = st.checkbox(
            "I confirm that I want to delete this candidate.",
            key="confirm_delete_candidate"
        )

        st.write("")

        if st.button(
            "🗑️ Delete Candidate",
            use_container_width=True,
            key="delete_candidate_button"
        ):

            if not confirm_delete:

                st.error(
                    "Please confirm the deletion before continuing."
                )

                return

            delete_cursor = db.cursor()

            try:

                # =================================================
                # DELETE ONLY
                # =================================================
                # IMPORTANT:
                # Backup is NOT inserted from Python.
                #
                # before_delete_candidate_trigger automatically
                # inserts the record into:
                #
                # 1. deleted_candidate_backup
                # 2. deleted_candidate_history
                # 3. candidate_history
                # 4. notification_queue
                #
                # after_delete_candidate_trigger automatically
                # inserts the record into:
                #
                # 1. candidate_history
                # 2. candidate_audit
                # 3. notification_queue
                # 4. employee_activity_history
                # =================================================

                delete_cursor.execute(
                    """
                    DELETE FROM candidate
                    WHERE candidate_id = %s
                    """,
                    (candidate_id,)
                )

                # =================================================
                # COMMIT
                # =================================================

                db.commit()

                st.success(
                    f"Candidate ID {candidate_id} was deleted "
                    f"successfully."
                )

                st.info(
                    "Database triggers have automatically stored "
                    "the backup and related history records."
                )

                st.session_state.confirm_delete_candidate = False

            except Exception as e:

                db.rollback()

                st.error(
                    f"Candidate deletion failed: {e}"
                )

            finally:

                delete_cursor.close()

    except Exception as e:

        st.error(
            f"Candidate Delete Load Error: {e}"
        )

    finally:

        cursor.close()


# =========================================================
# SEARCH CANDIDATE
# =========================================================

def show_search_candidate(db):

    st.subheader("🔍 Search Candidate")

    search_text = st.text_input(
        "Search by Candidate Name / Email / Phone",
        key="candidate_search_text"
    )

    if st.button(
        "🔍 Search",
        key="candidate_execute_search",
        use_container_width=True
    ):

        if not search_text.strip():

            st.warning(
                "Please enter a search value."
            )

            return

        cursor = db.cursor(dictionary=True)

        try:

            search_value = f"%{search_text.strip()}%"

            cursor.execute(
                """
                SELECT
                    candidate_id,
                    job_id,
                    first_name,
                    last_name,
                    gender,
                    email,
                    phone,
                    experience,
                    current_company,
                    expected_salary,
                    highest_qualification,
                    resume_link,
                    applied_date,
                    status
                FROM candidate
                WHERE
                    first_name LIKE %s
                    OR last_name LIKE %s
                    OR email LIKE %s
                    OR phone LIKE %s
                ORDER BY candidate_id DESC
                """,
                (
                    search_value,
                    search_value,
                    search_value,
                    search_value
                )
            )

            results = cursor.fetchall()

            if results:

                st.success(
                    f"{len(results)} candidate(s) found."
                )

                st.dataframe(
                    results,
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.info(
                    "No candidate was found."
                )

        except Exception as e:

            st.error(
                f"Search Error: {e}"
            )

        finally:

            cursor.close()


# =========================================================
# CANDIDATE LOGS MODULE
# =========================================================

def show_candidate_logs_module(db):

    st.subheader("📜 Candidate Logs")

    # =====================================================
    # LOG TABS
    # =====================================================

    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
        [
            "📊 Audit Logs",
            "📜 Candidate History",
            "🔄 Status History",
            "📦 Deleted Candidate Backup",
            "🗑️ Deleted Candidate History",
            "🔔 Notification Queue"
        ]
    )

    # =====================================================
    # AUDIT LOGS
    # =====================================================

    with tab1:

        show_candidate_logs(db)

    # =====================================================
    # CANDIDATE HISTORY
    # =====================================================

    with tab2:

        show_candidate_history(db)

    # =====================================================
    # STATUS HISTORY
    # =====================================================

    with tab3:

        show_status_history(db)

    # =====================================================
    # DELETED BACKUP
    # =====================================================

    with tab4:

        show_deleted_candidate_backup(db)

    # =====================================================
    # DELETED CANDIDATE HISTORY
    # =====================================================

    with tab5:

        show_deleted_candidate_history(db)

    # =====================================================
    # NOTIFICATION QUEUE
    # =====================================================

    with tab6:

        show_candidate_notification_queue(db)


# =========================================================
# AUDIT LOG
# =========================================================

def show_candidate_logs(db):

    st.markdown("### 📊 Candidate Audit Logs")

    cursor = db.cursor(dictionary=True)

    try:

        cursor.execute("""
            SELECT *
            FROM candidate_audit
            ORDER BY 1 DESC
        """)

        logs = cursor.fetchall()

        if logs:

            st.dataframe(
                logs,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info(
                "No candidate audit logs are available."
            )

    except Exception as e:

        st.error(
            f"Candidate Audit Load Error: {e}"
        )

    finally:

        cursor.close()


# =========================================================
# CANDIDATE HISTORY
# =========================================================

def show_candidate_history(db):

    st.markdown("### 📜 Candidate History")

    cursor = db.cursor(dictionary=True)

    try:

        cursor.execute("""
            SELECT *
            FROM candidate_history
            ORDER BY 1 DESC
        """)

        history = cursor.fetchall()

        if history:

            st.dataframe(
                history,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info(
                "No candidate history is available."
            )

    except Exception as e:

        st.error(
            f"Candidate History Load Error: {e}"
        )

    finally:

        cursor.close()


# =========================================================
# STATUS HISTORY
# =========================================================

def show_status_history(db):

    st.markdown("### 🔄 Candidate Status History")

    cursor = db.cursor(dictionary=True)

    try:

        cursor.execute("""
            SELECT *
            FROM candidate_status_history
            ORDER BY 1 DESC
        """)

        history = cursor.fetchall()

        if history:

            st.dataframe(
                history,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info(
                "No candidate status history is available."
            )

    except Exception as e:

        st.error(
            f"Candidate Status History Load Error: {e}"
        )

    finally:

        cursor.close()


# =========================================================
# DELETED CANDIDATE BACKUP
# =========================================================

def show_deleted_candidate_backup(db):

    st.markdown("### 📦 Deleted Candidate Backup")

    cursor = db.cursor(dictionary=True)

    try:

        cursor.execute("""
            SELECT
                backup_id,
                candidate_id,
                job_id,
                first_name,
                last_name,
                gender,
                email,
                phone,
                experience,
                current_company,
                expected_salary,
                highest_qualification,
                resume_link,
                applied_date,
                status,
                deleted_at
            FROM deleted_candidate_backup
            ORDER BY backup_id DESC
        """)

        deleted_candidates = cursor.fetchall()

        if deleted_candidates:

            st.success(
                f"{len(deleted_candidates)} deleted candidate "
                f"record(s) available."
            )

            st.dataframe(
                deleted_candidates,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info(
                "No deleted candidate records are available."
            )

    except Exception as e:

        st.error(
            f"Deleted Candidate Backup Load Error: {e}"
        )

    finally:

        cursor.close()


# =========================================================
# DELETED CANDIDATE HISTORY
# =========================================================

def show_deleted_candidate_history(db):

    st.markdown("### 🗑️ Deleted Candidate History")

    cursor = db.cursor(dictionary=True)

    try:

        cursor.execute("""
            SELECT *
            FROM deleted_candidate_history
            ORDER BY 1 DESC
        """)

        history = cursor.fetchall()

        if history:

            st.dataframe(
                history,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info(
                "No deleted candidate history is available."
            )

    except Exception as e:

        st.error(
            f"Deleted Candidate History Load Error: {e}"
        )

    finally:

        cursor.close()


# =========================================================
# NOTIFICATION QUEUE
# =========================================================

def show_candidate_notification_queue(db):

    st.markdown("### 🔔 Notification Queue")

    cursor = db.cursor(dictionary=True)

    try:

        cursor.execute("""
            SELECT *
            FROM notification_queue
            ORDER BY 1 DESC
        """)

        notifications = cursor.fetchall()

        if notifications:

            st.dataframe(
                notifications,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info(
                "No notifications are available."
            )

    except Exception as e:

        st.error(
            f"Notification Queue Load Error: {e}"
        )

    finally:

        cursor.close()