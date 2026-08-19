import streamlit as st
from datetime import date


# =========================================================
# JOB OPENINGS MODULE
# =========================================================

def show_job_openings_module(db):

    st.markdown(
        '<div class="page-title">Job Openings</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="page-subtitle">'
        'Job Opening Management System'
        '</div>',
        unsafe_allow_html=True
    )

    # =====================================================
    # SESSION STATE
    # =====================================================

    if "job_opening_action" not in st.session_state:
        st.session_state.job_opening_action = "View"

    # =====================================================
    # ACTION BUTTONS
    # =====================================================

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        if st.button(
            "➕ Add Job",
            key="job_add_btn",
            use_container_width=True
        ):
            st.session_state.job_opening_action = "Add"
            st.rerun()

    with col2:

        if st.button(
            "📋 View Jobs",
            key="job_view_btn",
            use_container_width=True
        ):
            st.session_state.job_opening_action = "View"
            st.rerun()

    with col3:

        if st.button(
            "✏️ Update Job",
            key="job_update_btn",
            use_container_width=True
        ):
            st.session_state.job_opening_action = "Update"
            st.rerun()

    with col4:

        if st.button(
            "🗑️ Delete Job",
            key="job_delete_btn",
            use_container_width=True
        ):
            st.session_state.job_opening_action = "Delete"
            st.rerun()

    st.divider()

    # =====================================================
    # SELECTED ACTION
    # =====================================================

    action = st.session_state.job_opening_action

    if action == "Add":

        show_add_job(db)

    elif action == "View":

        show_view_jobs(db)

    elif action == "Update":

        show_update_job(db)

    elif action == "Delete":

        show_delete_job(db)


# =========================================================
# ADD JOB
# =========================================================

def show_add_job(db):

    st.subheader("➕ Add New Job Opening")

    col1, col2 = st.columns(2)

    with col1:

        job_title = st.text_input(
            "Job Title *",
            key="job_add_title"
        )

    with col2:

        department = st.text_input(
            "Department *",
            key="job_add_department"
        )

    col3, col4 = st.columns(2)

    with col3:

        vacancies = st.number_input(
            "Vacancies *",
            min_value=1,
            step=1,
            key="job_add_vacancies"
        )

    with col4:

        experience_required = st.number_input(
            "Experience Required (Years)",
            min_value=0.0,
            step=0.1,
            format="%.1f",
            key="job_add_experience"
        )

    col5, col6 = st.columns(2)

    with col5:

        min_salary = st.number_input(
            "Minimum Salary",
            min_value=0.0,
            step=1000.0,
            format="%.2f",
            key="job_add_min_salary"
        )

    with col6:

        max_salary = st.number_input(
            "Maximum Salary",
            min_value=0.0,
            step=1000.0,
            format="%.2f",
            key="job_add_max_salary"
        )

    col7, col8 = st.columns(2)

    with col7:

        location = st.text_input(
            "Location",
            key="job_add_location"
        )

    with col8:

        job_type = st.selectbox(
            "Job Type",
            [
                "Full-Time",
                "Part-Time",
                "Internship",
                "Contract"
            ],
            key="job_add_type"
        )

    col9, col10 = st.columns(2)

    with col9:

        status = st.selectbox(
            "Status",
            [
                "Open",
                "Closed",
                "On Hold"
            ],
            key="job_add_status"
        )

    with col10:

        posted_date = st.date_input(
            "Posted Date",
            value=date.today(),
            max_value=date.today(),
            key="job_add_posted_date"
        )

    last_date_to_apply = st.date_input(
        "Last Date to Apply",
        value=date.today(),
        min_value=posted_date,
        key="job_add_last_date"
    )

    st.write("")

    if st.button(
        "💾 Save Job Opening",
        use_container_width=True,
        key="save_job_opening"
    ):

        if not job_title.strip():

            st.error("❌ Job Title is mandatory.")
            return

        if not department.strip():

            st.error("❌ Department is mandatory.")
            return

        if max_salary > 0 and min_salary > max_salary:

            st.error(
                "❌ Minimum Salary cannot be greater than Maximum Salary."
            )
            return

        cursor = db.cursor()

        try:

            query = """
                INSERT INTO job_openings
                (
                    job_title,
                    department,
                    vacancies,
                    experience_required,
                    min_salary,
                    max_salary,
                    location,
                    job_type,
                    status,
                    posted_date,
                    last_date_to_apply
                )
                VALUES
                (
                    %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s
                )
            """

            values = (
                job_title.strip(),
                department.strip(),
                vacancies,
                experience_required,
                min_salary,
                max_salary,
                location.strip(),
                job_type,
                status,
                posted_date,
                last_date_to_apply
            )

            cursor.execute(query, values)

            db.commit()

            job_id = cursor.lastrowid

            st.success(
                f"✅ Job Opening successfully created. "
                f"Job ID: {job_id}"
            )

        except Exception as e:

            db.rollback()

            st.error(
                f"❌ Job Opening could not be created: {e}"
            )

        finally:

            cursor.close()


# =========================================================
# VIEW JOBS
# =========================================================

def show_view_jobs(db):

    st.subheader("📋 Job Opening List")

    cursor = db.cursor(dictionary=True)

    try:

        cursor.execute("""
            SELECT
                job_id,
                job_title,
                department,
                vacancies,
                experience_required,
                min_salary,
                max_salary,
                location,
                job_type,
                status,
                posted_date,
                last_date_to_apply,
                created_at
            FROM job_openings
            ORDER BY job_id DESC
        """)

        jobs = cursor.fetchall()

        if jobs:

            st.dataframe(
                jobs,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info(
                "ℹ️ No job openings are available."
            )

    except Exception as e:

        st.error(
            f"❌ Job Opening Load Error: {e}"
        )

    finally:

        cursor.close()


# =========================================================
# UPDATE JOB
# =========================================================

def show_update_job(db):

    st.subheader("✏️ Update Job Opening")

    cursor = db.cursor(dictionary=True)

    try:

        cursor.execute("""
            SELECT
                job_id,
                job_title,
                department,
                vacancies,
                experience_required,
                min_salary,
                max_salary,
                location,
                job_type,
                status,
                posted_date,
                last_date_to_apply
            FROM job_openings
            ORDER BY job_id DESC
        """)

        jobs = cursor.fetchall()

        if not jobs:

            st.info("No job openings are available.")
            return

        job_options = {
            f"ID: {job['job_id']} | "
            f"{job['job_title']} | "
            f"{job['department']} | "
            f"Status: {job['status']}":
            job["job_id"]
            for job in jobs
        }

        selected_job = st.selectbox(
            "Select Job Opening *",
            list(job_options.keys()),
            key="update_job_select"
        )

        job_id = job_options[selected_job]

        cursor.execute("""
            SELECT *
            FROM job_openings
            WHERE job_id = %s
        """, (job_id,))

        job = cursor.fetchone()

        if not job:

            st.error("Job Opening record not found.")
            return

        st.divider()

        col1, col2 = st.columns(2)

        with col1:

            job_title = st.text_input(
                "Job Title *",
                value=job["job_title"] or "",
                key="update_job_title"
            )

        with col2:

            department = st.text_input(
                "Department *",
                value=job["department"] or "",
                key="update_job_department"
            )

        col3, col4 = st.columns(2)

        with col3:

            vacancies = st.number_input(
                "Vacancies *",
                min_value=1,
                value=int(job["vacancies"] or 1),
                step=1,
                key="update_job_vacancies"
            )

        with col4:

            experience_required = st.number_input(
                "Experience Required",
                min_value=0.0,
                value=float(
                    job["experience_required"] or 0
                ),
                step=0.1,
                format="%.1f",
                key="update_job_experience"
            )

        col5, col6 = st.columns(2)

        with col5:

            min_salary = st.number_input(
                "Minimum Salary",
                min_value=0.0,
                value=float(job["min_salary"] or 0),
                step=1000.0,
                format="%.2f",
                key="update_job_min_salary"
            )

        with col6:

            max_salary = st.number_input(
                "Maximum Salary",
                min_value=0.0,
                value=float(job["max_salary"] or 0),
                step=1000.0,
                format="%.2f",
                key="update_job_max_salary"
            )

        col7, col8 = st.columns(2)

        with col7:

            location = st.text_input(
                "Location",
                value=job["location"] or "",
                key="update_job_location"
            )

        with col8:

            job_types = [
                "Full-Time",
                "Part-Time",
                "Internship",
                "Contract"
            ]

            current_type = job["job_type"]

            type_index = (
                job_types.index(current_type)
                if current_type in job_types
                else 0
            )

            job_type = st.selectbox(
                "Job Type",
                job_types,
                index=type_index,
                key="update_job_type"
            )

        col9, col10 = st.columns(2)

        with col9:

            statuses = [
                "Open",
                "Closed",
                "On Hold"
            ]

            current_status = job["status"]

            status_index = (
                statuses.index(current_status)
                if current_status in statuses
                else 0
            )

            status = st.selectbox(
                "Status",
                statuses,
                index=status_index,
                key="update_job_status"
            )

        with col10:

            posted_date = st.date_input(
                "Posted Date",
                value=job["posted_date"],
                max_value=date.today(),
                key="update_job_posted_date"
            )

        last_date_to_apply = st.date_input(
            "Last Date to Apply",
            value=job["last_date_to_apply"],
            min_value=posted_date,
            key="update_job_last_date"
        )

        st.write("")

        if st.button(
            "💾 Update Job Opening",
            use_container_width=True,
            key="update_job_button"
        ):

            if not job_title.strip():

                st.error("❌ Job Title is mandatory.")
                return

            if not department.strip():

                st.error("❌ Department is mandatory.")
                return

            if max_salary > 0 and min_salary > max_salary:

                st.error(
                    "❌ Minimum Salary cannot be greater than Maximum Salary."
                )
                return

            update_cursor = db.cursor()

            try:

                query = """
                    UPDATE job_openings
                    SET
                        job_title = %s,
                        department = %s,
                        vacancies = %s,
                        experience_required = %s,
                        min_salary = %s,
                        max_salary = %s,
                        location = %s,
                        job_type = %s,
                        status = %s,
                        posted_date = %s,
                        last_date_to_apply = %s
                    WHERE job_id = %s
                """

                values = (
                    job_title.strip(),
                    department.strip(),
                    vacancies,
                    experience_required,
                    min_salary,
                    max_salary,
                    location.strip(),
                    job_type,
                    status,
                    posted_date,
                    last_date_to_apply,
                    job_id
                )

                update_cursor.execute(
                    query,
                    values
                )

                db.commit()

                st.success(
                    f"✅ Job ID {job_id} successfully updated."
                )

            except Exception as e:

                db.rollback()

                st.error(
                    f"❌ Job update failed: {e}"
                )

            finally:

                update_cursor.close()

    except Exception as e:

        st.error(
            f"❌ Job Update Load Error: {e}"
        )

    finally:

        cursor.close()


# =========================================================
# DELETE JOB
# =========================================================

def show_delete_job(db):

    st.subheader("🗑️ Delete Job Opening")

    cursor = db.cursor(dictionary=True)

    try:

        cursor.execute("""
            SELECT
                job_id,
                job_title,
                department,
                vacancies,
                status
            FROM job_openings
            ORDER BY job_id DESC
        """)

        jobs = cursor.fetchall()

        if not jobs:

            st.info("No job openings are available for deletion.")
            return

        job_options = {
            f"ID: {job['job_id']} | "
            f"{job['job_title']} | "
            f"{job['department']} | "
            f"Status: {job['status']}":
            job["job_id"]
            for job in jobs
        }

        selected_job = st.selectbox(
            "Select Job Opening *",
            list(job_options.keys()),
            key="delete_job_select"
        )

        job_id = job_options[selected_job]

        st.warning(
            "⚠️ Deleting a Job Opening may affect candidates "
            "associated with this job."
        )

        confirm_delete = st.checkbox(
            "I confirm that I want to delete this Job Opening.",
            key="confirm_delete_job"
        )

        if st.button(
            "🗑️ Delete Job Opening",
            use_container_width=True,
            key="delete_job_button"
        ):

            if not confirm_delete:

                st.error(
                    "Please confirm the deletion before continuing."
                )

                return

            delete_cursor = db.cursor()

            try:

                delete_cursor.execute(
                    """
                    DELETE FROM job_openings
                    WHERE job_id = %s
                    """,
                    (job_id,)
                )

                db.commit()

                st.success(
                    f"✅ Job ID {job_id} successfully deleted."
                )

            except Exception as e:

                db.rollback()

                st.error(
                    f"❌ Job deletion failed: {e}"
                )

            finally:

                delete_cursor.close()

    except Exception as e:

        st.error(
            f"❌ Job Delete Load Error: {e}"
        )

    finally:

        cursor.close()