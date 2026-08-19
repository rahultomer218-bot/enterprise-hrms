import streamlit as st
from datetime import date, time, timedelta, datetime


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def _safe_date(value):
    """Convert MySQL date/datetime/string into Python date."""
    if value is None:
        return date.today()

    if isinstance(value, datetime):
        return value.date()

    if isinstance(value, date):
        return value

    try:
        return date.fromisoformat(str(value)[:10])
    except Exception:
        return date.today()


def _safe_time(value):
    """Convert MySQL TIME / timedelta / string into Python time."""
    if value is None:
        return time(9, 0, 0)

    if isinstance(value, time):
        return value

    if isinstance(value, datetime):
        return value.time()

    if isinstance(value, timedelta):
        total_seconds = int(value.total_seconds()) % 86400

        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60

        return time(hours, minutes, seconds)

    try:
        value_string = str(value)

        if "." in value_string:
            value_string = value_string.split(".")[0]

        return time.fromisoformat(value_string)

    except Exception:
        return time(9, 0, 0)


def _safe_text(value):
    """Convert None to empty string."""
    return "" if value is None else str(value)


# =========================================================
# INTERVIEW MODULE
# =========================================================

def show_interview_module(db):

    st.markdown(
        '<div class="page-title">Interview</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="page-subtitle">'
        'Interview Management System'
        '</div>',
        unsafe_allow_html=True
    )

    # =====================================================
    # SESSION STATE
    # =====================================================

    if "interview_action" not in st.session_state:
        st.session_state.interview_action = "Add"

    # =====================================================
    # ACTION BUTTONS
    # =====================================================

    col1, col2, col3, col4, col5, col6 = st.columns(6)

    with col1:
        if st.button(
            "➕ Add",
            key="interview_add_btn",
            use_container_width=True
        ):
            st.session_state.interview_action = "Add"
            st.rerun()

    with col2:
        if st.button(
            "📋 View",
            key="interview_view_btn",
            use_container_width=True
        ):
            st.session_state.interview_action = "View"
            st.rerun()

    with col3:
        if st.button(
            "✏️ Update",
            key="interview_update_btn",
            use_container_width=True
        ):
            st.session_state.interview_action = "Update"
            st.rerun()

    with col4:
        if st.button(
            "🗑️ Delete",
            key="interview_delete_btn",
            use_container_width=True
        ):
            st.session_state.interview_action = "Delete"
            st.rerun()

    with col5:
        if st.button(
            "🔍 Search",
            key="interview_search_btn",
            use_container_width=True
        ):
            st.session_state.interview_action = "Search"
            st.rerun()

    with col6:
        if st.button(
            "📜 Logs",
            key="interview_logs_btn",
            use_container_width=True
        ):
            st.session_state.interview_action = "Logs"
            st.rerun()

    st.divider()

    # =====================================================
    # ACTION
    # =====================================================

    action = st.session_state.interview_action

    if action == "Add":
        show_add_interview(db)

    elif action == "View":
        show_view_interviews(db)

    elif action == "Update":
        show_update_interview(db)

    elif action == "Delete":
        show_delete_interview(db)

    elif action == "Search":
        show_search_interview(db)

    elif action == "Logs":
        show_interview_logs(db)


# =========================================================
# ADD INTERVIEW
# =========================================================

def show_add_interview(db):

    st.subheader("➕ Schedule Interview")

    cursor = db.cursor(dictionary=True)

    try:

        cursor.execute("""
            SELECT
                candidate_id,
                first_name,
                last_name,
                email,
                job_id
            FROM candidate
            ORDER BY candidate_id DESC
        """)

        candidates = cursor.fetchall()

        if not candidates:
            st.warning(
                "No Selected candidates are available for interview."
            )
            return

        candidate_options = {}

        for candidate in candidates:

            name = (
                f"{_safe_text(candidate['first_name'])} "
                f"{_safe_text(candidate['last_name'])}"
            ).strip()

            label = (
                f"ID: {candidate['candidate_id']} | "
                f"{name} | "
                f"{_safe_text(candidate['email'])}"
            )

            candidate_options[label] = candidate["candidate_id"]

        selected_candidate = st.selectbox(
            "Candidate *",
            list(candidate_options.keys()),
            key="interview_candidate_select"
        )

        candidate_id = candidate_options[selected_candidate]

        selected_candidate_data = next(
            c for c in candidates
            if c["candidate_id"] == candidate_id
        )

        job_id = selected_candidate_data["job_id"]

        st.divider()

        st.markdown("### 📋 Interview Information")

        col1, col2 = st.columns(2)

        with col1:
            interview_round = st.text_input(
                "Interview Round *",
                placeholder="Technical Round",
                key="add_interview_round"
            )

        with col2:
            interviewer = st.text_input(
                "Interviewer *",
                placeholder="Interviewer Name",
                key="add_interviewer"
            )

        col3, col4 = st.columns(2)

        with col3:
            interview_date = st.date_input(
                "Interview Date *",
                value=date.today(),
                key="add_interview_date"
            )

        with col4:
            interview_time = st.time_input(
                "Interview Time *",
                value=time(9, 0),
                key="add_interview_time"
            )

        col5, col6 = st.columns(2)

        with col5:
            interview_mode = st.selectbox(
                "Interview Mode *",
                ["Online", "Offline"],
                key="add_interview_mode"
            )

        with col6:
            status = st.selectbox(
                "Status",
                ["Scheduled"],
                key="add_interview_status"
            )

        meeting_link = ""

        if interview_mode == "Online":

            meeting_link = st.text_input(
                "Meeting Link *",
                placeholder="https://meet.google.com/...",
                key="add_meeting_link"
            )

        else:

            st.info(
                "Offline interview selected. "
                "Meeting link is not required."
            )

        st.divider()

        if st.button(
            "💾 Schedule Interview",
            use_container_width=True,
            key="save_interview_button"
        ):

            if not interview_round.strip():
                st.error("Interview Round is mandatory.")
                return

            if not interviewer.strip():
                st.error("Interviewer is mandatory.")
                return

            if (
                interview_mode == "Online"
                and not meeting_link.strip()
            ):
                st.error(
                    "Meeting Link is mandatory for Online interview."
                )
                return

            save_cursor = db.cursor()

            try:

                query = """
                    INSERT INTO interview_schedule
                    (
                        candidate_id,
                        interview_round,
                        interviewer,
                        interview_date,
                        interview_time,
                        interview_mode,
                        meeting_link,
                        status,
                        job_id,
                        offer_id
                    )
                    VALUES
                    (
                        %s, %s, %s, %s, %s,
                        %s, %s, %s, %s, NULL
                    )
                """

                values = (
                    candidate_id,
                    interview_round.strip(),
                    interviewer.strip(),
                    interview_date,
                    interview_time,
                    interview_mode,
                    meeting_link.strip(),
                    status,
                    job_id
                )

                save_cursor.execute(query, values)

                db.commit()

                interview_id = save_cursor.lastrowid

                st.success(
                    f"Interview successfully scheduled. "
                    f"Interview ID: {interview_id}"
                )

            except Exception as e:

                db.rollback()

                st.error(
                    f"Interview scheduling failed: {e}"
                )

            finally:
                save_cursor.close()

    except Exception as e:

        st.error(
            f"Interview Load Error: {e}"
        )

    finally:
        cursor.close()


# =========================================================
# VIEW INTERVIEWS
# =========================================================

def show_view_interviews(db):

    st.subheader("📋 Interview Schedule")

    cursor = db.cursor(dictionary=True)

    try:

        cursor.execute("""
            SELECT
                i.interview_id,
                i.candidate_id,

                CONCAT(
                    COALESCE(c.first_name, ''),
                    ' ',
                    COALESCE(c.last_name, '')
                ) AS candidate_name,

                c.email,
                i.job_id,
                i.interview_round,
                i.interviewer,
                i.interview_date,
                i.interview_time,
                i.interview_mode,
                i.meeting_link,
                i.status,
                i.offer_id

            FROM interview_schedule i

            LEFT JOIN candidate c
                ON i.candidate_id = c.candidate_id

            ORDER BY i.interview_id DESC
        """)

        interviews = cursor.fetchall()

        if interviews:

            st.dataframe(
                interviews,
                use_container_width=True,
                hide_index=True
            )

            st.success(
                f"{len(interviews)} interview(s) found."
            )

        else:

            st.info(
                "No interviews are available."
            )

    except Exception as e:

        st.error(
            f"Interview Load Error: {e}"
        )

    finally:
        cursor.close()


# =========================================================
# UPDATE INTERVIEW
# =========================================================

def show_update_interview(db):

    st.subheader("✏️ Update Interview")

    cursor = db.cursor(dictionary=True)

    try:

        cursor.execute("""
            SELECT
                i.interview_id,
                i.candidate_id,

                CONCAT(
                    COALESCE(c.first_name, ''),
                    ' ',
                    COALESCE(c.last_name, '')
                ) AS candidate_name,

                c.email,
                i.interview_round,
                i.interviewer,
                i.interview_date,
                i.interview_time,
                i.interview_mode,
                i.meeting_link,
                i.status,
                i.job_id,
                i.offer_id

            FROM interview_schedule i

            LEFT JOIN candidate c
                ON i.candidate_id = c.candidate_id

            ORDER BY i.interview_id DESC
        """)

        interviews = cursor.fetchall()

        if not interviews:

            st.info(
                "No interviews are available to update."
            )

            return

        interview_options = {}

        for row in interviews:

            candidate_name = (
                _safe_text(row["candidate_name"])
                .strip()
                or "Unknown Candidate"
            )

            interview_round = (
                _safe_text(row["interview_round"])
                or "No Round"
            )

            interview_date_display = (
                str(row["interview_date"])
                if row["interview_date"] is not None
                else "No Date"
            )

            label = (
                f"ID: {row['interview_id']} | "
                f"{candidate_name} | "
                f"{interview_round} | "
                f"{interview_date_display}"
            )

            interview_options[label] = row["interview_id"]

        selected_label = st.selectbox(
            "Select Interview *",
            list(interview_options.keys()),
            key="update_interview_select_clean"
        )

        interview_id = interview_options[selected_label]

        selected_data = next(
            row for row in interviews
            if row["interview_id"] == interview_id
        )

        st.divider()

        st.markdown("### 📋 Interview Information")

        candidate_col1, candidate_col2 = st.columns(2)

        with candidate_col1:

            st.text_input(
                "Candidate",
                value=(
                    _safe_text(
                        selected_data["candidate_name"]
                    ).strip()
                    or "Unknown Candidate"
                ),
                disabled=True,
                key=f"update_candidate_{interview_id}"
            )

        with candidate_col2:

            st.text_input(
                "Email",
                value=_safe_text(
                    selected_data["email"]
                ),
                disabled=True,
                key=f"update_email_{interview_id}"
            )

        col1, col2 = st.columns(2)

        with col1:

            interview_round = st.text_input(
                "Interview Round *",
                value=_safe_text(
                    selected_data["interview_round"]
                ),
                key=f"update_round_{interview_id}"
            )

        with col2:

            interviewer = st.text_input(
                "Interviewer *",
                value=_safe_text(
                    selected_data["interviewer"]
                ),
                key=f"update_interviewer_{interview_id}"
            )

        col3, col4 = st.columns(2)

        with col3:

            interview_date = st.date_input(
                "Interview Date *",
                value=_safe_date(
                    selected_data["interview_date"]
                ),
                key=f"update_date_{interview_id}"
            )

        with col4:

            interview_time = st.time_input(
                "Interview Time *",
                value=_safe_time(
                    selected_data["interview_time"]
                ),
                key=f"update_time_{interview_id}"
            )

        col5, col6 = st.columns(2)

        with col5:

            current_mode = (
                selected_data["interview_mode"]
            )

            if current_mode not in [
                "Online",
                "Offline"
            ]:
                current_mode = "Online"

            interview_mode = st.selectbox(
                "Interview Mode *",
                ["Online", "Offline"],
                index=[
                    "Online",
                    "Offline"
                ].index(current_mode),
                key=f"update_mode_{interview_id}"
            )

        with col6:

            status_options = [
                "Scheduled",
                "Completed",
                "Cancelled"
            ]

            current_status = selected_data["status"]

            if current_status not in status_options:
                current_status = "Scheduled"

            status = st.selectbox(
                "Status",
                status_options,
                index=status_options.index(
                    current_status
                ),
                key=f"update_status_{interview_id}"
            )

        current_link = _safe_text(
            selected_data["meeting_link"]
        )

        if interview_mode == "Online":

            meeting_link = st.text_input(
                "Meeting Link *",
                value=current_link,
                placeholder="https://meet.google.com/...",
                key=f"update_link_{interview_id}"
            )

        else:

            meeting_link = ""

            st.info(
                "Offline interview selected. "
                "Meeting link is not required."
            )

        st.divider()

        if st.button(
            "💾 Update Interview",
            use_container_width=True,
            key=f"update_button_{interview_id}"
        ):

            if not interview_round.strip():

                st.error(
                    "Interview Round is mandatory."
                )

                return

            if not interviewer.strip():

                st.error(
                    "Interviewer is mandatory."
                )

                return

            if (
                interview_mode == "Online"
                and not meeting_link.strip()
            ):

                st.error(
                    "Meeting Link is mandatory "
                    "for Online interview."
                )

                return

            update_cursor = db.cursor()

            try:

                update_query = """
                    UPDATE interview_schedule
                    SET
                        interview_round = %s,
                        interviewer = %s,
                        interview_date = %s,
                        interview_time = %s,
                        interview_mode = %s,
                        meeting_link = %s,
                        status = %s
                    WHERE interview_id = %s
                """

                update_values = (
                    interview_round.strip(),
                    interviewer.strip(),
                    interview_date,
                    interview_time,
                    interview_mode,
                    meeting_link.strip(),
                    status,
                    interview_id
                )

                update_cursor.execute(
                    update_query,
                    update_values
                )

                db.commit()

                st.success(
                    f"Interview ID {interview_id} "
                    f"updated successfully."
                )

                st.rerun()

            except Exception as e:

                db.rollback()

                st.error(
                    f"Interview Update Error: {e}"
                )

            finally:

                update_cursor.close()

    except Exception as e:

        st.error(
            f"Interview Update Load Error: {e}"
        )

    finally:

        cursor.close()


# =========================================================
# DELETE INTERVIEW
# =========================================================

def show_delete_interview(db):

    st.subheader("🗑️ Delete Interview")

    cursor = db.cursor(dictionary=True)

    try:

        cursor.execute("""
            SELECT
                i.interview_id,
                i.candidate_id,

                CONCAT(
                    COALESCE(c.first_name, ''),
                    ' ',
                    COALESCE(c.last_name, '')
                ) AS candidate_name,

                c.email,
                i.interview_round,
                i.interviewer,
                i.interview_date,
                i.interview_time,
                i.interview_mode,
                i.status,
                i.job_id,
                i.offer_id

            FROM interview_schedule i

            LEFT JOIN candidate c
                ON i.candidate_id = c.candidate_id

            ORDER BY i.interview_id DESC
        """)

        interviews = cursor.fetchall()

        if not interviews:

            st.info(
                "No interviews are available to delete."
            )

            return

        interview_options = {}

        for row in interviews:

            candidate_name = (
                _safe_text(row["candidate_name"]).strip()
                or "Unknown Candidate"
            )

            interview_round = (
                _safe_text(row["interview_round"])
                or "Unknown Round"
            )

            interview_date = (
                str(row["interview_date"])
                if row["interview_date"] is not None
                else "No Date"
            )

            interview_time = (
                str(row["interview_time"])
                if row["interview_time"] is not None
                else "No Time"
            )

            label = (
                f"ID: {row['interview_id']} | "
                f"{candidate_name} | "
                f"{interview_round} | "
                f"{interview_date} | "
                f"{interview_time}"
            )

            interview_options[label] = row["interview_id"]

        selected_label = st.selectbox(
            "Select Interview to Delete *",
            list(interview_options.keys()),
            key="delete_interview_select_clean"
        )

        interview_id = interview_options[selected_label]

        selected_data = next(
            row for row in interviews
            if row["interview_id"] == interview_id
        )

        st.divider()

        st.markdown("### 📋 Interview Details")

        col1, col2, col3 = st.columns(3)

        with col1:

            st.write(
                f"**Interview ID:** "
                f"{selected_data['interview_id']}"
            )

            st.write(
                f"**Candidate ID:** "
                f"{selected_data['candidate_id']}"
            )

            st.write(
                f"**Candidate:** "
                f"{_safe_text(selected_data['candidate_name']).strip()}"
            )

        with col2:

            st.write(
                f"**Interview Round:** "
                f"{selected_data['interview_round']}"
            )

            st.write(
                f"**Interviewer:** "
                f"{selected_data['interviewer']}"
            )

            st.write(
                f"**Status:** "
                f"{selected_data['status']}"
            )

        with col3:

            st.write(
                f"**Interview Date:** "
                f"{selected_data['interview_date']}"
            )

            st.write(
                f"**Interview Time:** "
                f"{selected_data['interview_time']}"
            )

            st.write(
                f"**Mode:** "
                f"{selected_data['interview_mode']}"
            )

        st.divider()

        st.warning(
            "⚠️ This will permanently delete the interview "
            "from interview_schedule. Your database triggers "
            "will perform their configured history/backup actions."
        )

        confirm_delete = st.checkbox(
            "I confirm that I want to permanently delete this interview.",
            key=f"confirm_delete_{interview_id}"
        )

        if st.button(
            "🗑️ Delete Interview",
            use_container_width=True,
            key=f"delete_button_{interview_id}"
        ):

            if not confirm_delete:

                st.error(
                    "Please confirm the deletion first."
                )

                return

            delete_cursor = db.cursor()

            try:

                delete_cursor.execute(
                    """
                    DELETE FROM interview_schedule
                    WHERE interview_id = %s
                    """,
                    (interview_id,)
                )

                db.commit()

                st.success(
                    f"Interview ID {interview_id} "
                    f"deleted successfully."
                )

                st.rerun()

            except Exception as e:

                db.rollback()

                st.error(
                    f"Interview Delete Error: {e}"
                )

            finally:

                delete_cursor.close()

    except Exception as e:

        st.error(
            f"Interview Delete Load Error: {e}"
        )

    finally:

        cursor.close()


# =========================================================
# SEARCH INTERVIEW
# =========================================================

def show_search_interview(db):

    st.subheader("🔍 Search Interview")

    search_text = st.text_input(
        "Search by Candidate Name / Email / Interviewer",
        key="interview_search_text_clean"
    )

    if st.button(
        "🔍 Search",
        key="execute_interview_search_clean",
        use_container_width=True
    ):

        if not search_text.strip():

            st.warning(
                "Please enter a search value."
            )

            return

        cursor = db.cursor(dictionary=True)

        try:

            search_value = (
                f"%{search_text.strip()}%"
            )

            cursor.execute(
                """
                SELECT
                    i.interview_id,
                    i.candidate_id,

                    CONCAT(
                        COALESCE(c.first_name, ''),
                        ' ',
                        COALESCE(c.last_name, '')
                    ) AS candidate_name,

                    c.email,
                    i.interview_round,
                    i.interviewer,
                    i.interview_date,
                    i.interview_time,
                    i.interview_mode,
                    i.status

                FROM interview_schedule i

                LEFT JOIN candidate c
                    ON i.candidate_id = c.candidate_id

                WHERE
                    c.first_name LIKE %s
                    OR c.last_name LIKE %s
                    OR c.email LIKE %s
                    OR i.interviewer LIKE %s
                    OR i.interview_round LIKE %s

                ORDER BY i.interview_id DESC
                """,
                (
                    search_value,
                    search_value,
                    search_value,
                    search_value,
                    search_value
                )
            )

            results = cursor.fetchall()

            if results:

                st.success(
                    f"{len(results)} interview(s) found."
                )

                st.dataframe(
                    results,
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.info(
                    "No interview was found."
                )

        except Exception as e:

            st.error(
                f"Interview Search Error: {e}"
            )

        finally:

            cursor.close()


# =========================================================
# INTERVIEW LOGS
# =========================================================

def show_interview_logs(db):

    st.subheader("📜 Interview Logs")

    st.markdown(
        "View interview history, deleted interviews "
        "and interview feedback."
    )

    # =====================================================
    # IMPORTANT:
    # ONLY ONE SET OF TABS
    # This fixes duplicate History / Deleted / Feedback.
    # =====================================================

    tab1, tab2, tab3 = st.tabs(
        [
            "📜 Interview History",
            "📦 Deleted Interviews",
            "📝 Interview Feedback"
        ]
    )

    # =====================================================
    # TAB 1 — HISTORY
    # =====================================================

    with tab1:

        st.markdown("### 📜 Interview History")

        cursor = db.cursor(dictionary=True)

        try:

            # DISTINCT prevents duplicate display
            # if duplicate rows exist in the history table.

            cursor.execute("""
                SELECT DISTINCT
                    h.history_id,
                    h.interview_id,
                    h.candidate_id,

                    CONCAT(
                        COALESCE(c.first_name, ''),
                        ' ',
                        COALESCE(c.last_name, '')
                    ) AS candidate_name,

                    h.action_type,
                    h.old_status,
                    h.new_status,
                    h.action_by,
                    h.action_time,
                    h.remarks

                FROM interview_history h

                LEFT JOIN candidate c
                    ON h.candidate_id = c.candidate_id

                ORDER BY h.history_id DESC
            """)

            history = cursor.fetchall()

            if history:

                st.success(
                    f"{len(history)} interview history record(s) found."
                )

                st.dataframe(
                    history,
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.info(
                    "No interview history is available."
                )

        except Exception as e:

            st.error(
                f"Interview History Load Error: {e}"
            )

        finally:

            cursor.close()

    # =====================================================
    # TAB 2 — DELETED INTERVIEWS
    # =====================================================

    with tab2:

        st.markdown("### 📦 Deleted Interviews")

        cursor = db.cursor(dictionary=True)

        try:

            cursor.execute("""
                SELECT
                    backup_id,
                    interview_id,
                    candidate_id,
                    interview_round,
                    interviewer,
                    interview_date,
                    interview_time,
                    interview_mode,
                    meeting_link,
                    status,
                    deleted_at

                FROM deleted_interview_backup

                ORDER BY backup_id DESC
            """)

            backups = cursor.fetchall()

            if backups:

                st.success(
                    f"{len(backups)} deleted interview backup(s) found."
                )

                st.dataframe(
                    backups,
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.info(
                    "No deleted interviews are available."
                )

        except Exception as e:

            st.error(
                f"Deleted Interview Backup Load Error: {e}"
            )

        finally:

            cursor.close()

    # =====================================================
    # TAB 3 — INTERVIEW FEEDBACK
    # =====================================================

    with tab3:

        st.markdown("### 📝 Interview Feedback")

        cursor = db.cursor(dictionary=True)

        try:

            # IMPORTANT:
            # Do NOT join interview_schedule here.
            #
            # Why?
            # Once an interview is deleted, the parent interview
            # may no longer exist.
            #
            # Feedback should still be visible from
            # interview_feedback itself.

            cursor.execute("""
                SELECT
                    f.feedback_id,
                    f.interview_id,
                    f.technical_rating,
                    f.communication_rating,
                    f.overall_rating,
                    f.feedback,
                    f.recommendation

                FROM interview_feedback f

                ORDER BY f.feedback_id DESC
            """)

            feedback = cursor.fetchall()

            if feedback:

                st.success(
                    f"{len(feedback)} interview feedback record(s) found."
                )

                st.dataframe(
                    feedback,
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.info(
                    "No interview feedback is available."
                )

        except Exception as e:

            st.error(
                f"Interview Feedback Load Error: {e}"
            )

        finally:

            cursor.close()


# =========================================================
# INTERVIEW FEEDBACK MODULE
# =========================================================

def show_interview_feedback(db):

    st.subheader("📝 Interview Feedback")

    cursor = db.cursor(dictionary=True)

    try:

        # -------------------------------------------------
        # GET COMPLETED INTERVIEWS
        # -------------------------------------------------

        cursor.execute("""
            SELECT
                i.interview_id,
                i.candidate_id,

                CONCAT(
                    COALESCE(c.first_name, ''),
                    ' ',
                    COALESCE(c.last_name, '')
                ) AS candidate_name,

                c.email,
                i.interview_round,
                i.interviewer,
                i.interview_date,
                i.interview_time,
                i.status

            FROM interview_schedule i

            LEFT JOIN candidate c
                ON i.candidate_id = c.candidate_id

            WHERE i.status = 'Completed'

            ORDER BY i.interview_id DESC
        """)

        interviews = cursor.fetchall()

        if not interviews:

            st.info(
                "No Completed interviews are available for feedback."
            )

            return

        interview_options = {}

        for interview in interviews:

            candidate_name = (
                _safe_text(
                    interview["candidate_name"]
                ).strip()
                or "Unknown Candidate"
            )

            label = (
                f"ID: {interview['interview_id']} | "
                f"{candidate_name} | "
                f"{_safe_text(interview['interview_round'])} | "
                f"{interview['interview_date']}"
            )

            interview_options[label] = (
                interview["interview_id"]
            )

        selected_label = st.selectbox(
            "Select Interview *",
            list(interview_options.keys()),
            key="feedback_interview_select_clean"
        )

        interview_id = interview_options[selected_label]

        selected_data = next(
            i for i in interviews
            if i["interview_id"] == interview_id
        )

        st.divider()

        st.markdown("### 👤 Candidate Information")

        col1, col2, col3 = st.columns(3)

        with col1:

            st.write(
                f"**Candidate:** "
                f"{_safe_text(selected_data['candidate_name']).strip()}"
            )

        with col2:

            st.write(
                f"**Interview Round:** "
                f"{selected_data['interview_round']}"
            )

        with col3:

            st.write(
                f"**Interviewer:** "
                f"{selected_data['interviewer']}"
            )

        st.divider()

        st.markdown("### ⭐ Interview Ratings")

        col1, col2, col3 = st.columns(3)

        with col1:

            technical_rating = st.selectbox(
                "Technical Rating *",
                [1, 2, 3, 4, 5],
                key="technical_rating_clean"
            )

        with col2:

            communication_rating = st.selectbox(
                "Communication Rating *",
                [1, 2, 3, 4, 5],
                key="communication_rating_clean"
            )

        with col3:

            overall_rating = st.selectbox(
                "Overall Rating *",
                [1, 2, 3, 4, 5],
                key="overall_rating_clean"
            )

        feedback = st.text_area(
            "Feedback *",
            placeholder="Enter detailed interview feedback...",
            max_chars=500,
            key="interview_feedback_text_clean"
        )

        recommendation = st.selectbox(
            "Recommendation *",
            [
                "Selected",
                "Rejected",
                "Hold"
            ],
            key="interview_recommendation_clean"
        )

        st.divider()

        if st.button(
            "💾 Save Interview Feedback",
            use_container_width=True,
            key="save_interview_feedback_clean"
        ):

            if not feedback.strip():

                st.error(
                    "Feedback is mandatory."
                )

                return

            save_cursor = db.cursor()

            try:

                # -------------------------------------------------
                # CHECK DUPLICATE FEEDBACK
                # -------------------------------------------------

                save_cursor.execute(
                    """
                    SELECT feedback_id
                    FROM interview_feedback
                    WHERE interview_id = %s
                    LIMIT 1
                    """,
                    (interview_id,)
                )

                existing = save_cursor.fetchone()

                if existing:

                    st.error(
                        "Feedback already exists for this interview."
                    )

                    return

                # -------------------------------------------------
                # INSERT FEEDBACK
                # -------------------------------------------------

                save_cursor.execute(
                    """
                    INSERT INTO interview_feedback
                    (
                        interview_id,
                        technical_rating,
                        communication_rating,
                        overall_rating,
                        feedback,
                        recommendation
                    )
                    VALUES
                    (
                        %s,
                        %s,
                        %s,
                        %s,
                        %s,
                        %s
                    )
                    """,
                    (
                        interview_id,
                        technical_rating,
                        communication_rating,
                        overall_rating,
                        feedback.strip(),
                        recommendation
                    )
                )

                db.commit()

                feedback_id = save_cursor.lastrowid

                st.success(
                    f"Interview feedback saved successfully. "
                    f"Feedback ID: {feedback_id}"
                )

                st.rerun()

            except Exception as e:

                db.rollback()

                st.error(
                    f"Interview Feedback Save Error: {e}"
                )

            finally:

                save_cursor.close()

    except Exception as e:

        st.error(
            f"Interview Feedback Load Error: {e}"
        )

    finally:

        cursor.close()