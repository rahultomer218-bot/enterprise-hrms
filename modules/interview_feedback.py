import streamlit as st


# =========================================================
# INTERVIEW FEEDBACK MODULE
# =========================================================


def show_interview_feedback(db):

    st.markdown(
        '<div class="page-title">Interview Feedback</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="page-subtitle">'
        'Interview Evaluation & Feedback Management'
        '</div>',
        unsafe_allow_html=True
    )

    # =====================================================
    # SESSION STATE
    # =====================================================

    if "feedback_action" not in st.session_state:
        st.session_state.feedback_action = "Add"

    # =====================================================
    # NAVIGATION
    # =====================================================

    col1, col2, col3, col4, col5, col6 = st.columns(6)

    with col1:

        if st.button(
            "➕ Add",
            key="feedback_add_nav",
            use_container_width=True
        ):
            st.session_state.feedback_action = "Add"
            st.rerun()

    with col2:

        if st.button(
            "📋 View",
            key="feedback_view_nav",
            use_container_width=True
        ):
            st.session_state.feedback_action = "View"
            st.rerun()

    with col3:

        if st.button(
            "✏️ Update",
            key="feedback_update_nav",
            use_container_width=True
        ):
            st.session_state.feedback_action = "Update"
            st.rerun()

    with col4:

        if st.button(
            "🗑️ Delete",
            key="feedback_delete_nav",
            use_container_width=True
        ):
            st.session_state.feedback_action = "Delete"
            st.rerun()

    with col5:

        if st.button(
            "🔍 Search",
            key="feedback_search_nav",
            use_container_width=True
        ):
            st.session_state.feedback_action = "Search"
            st.rerun()

    with col6:

        if st.button(
            "📜 Logs",
            key="feedback_logs_nav",
            use_container_width=True
        ):
            st.session_state.feedback_action = "Logs"
            st.rerun()

    st.divider()

    # =====================================================
    # CURRENT ACTION
    # =====================================================

    action = st.session_state.feedback_action

    # =====================================================
    # ROUTING
    # =====================================================

    if action == "Add":

        show_add_feedback(db)

    elif action == "View":

        show_view_feedback(db)

    elif action == "Update":

        show_update_feedback(db)

    elif action == "Delete":

        show_delete_feedback(db)

    elif action == "Search":

        show_search_feedback(db)

    elif action == "Logs":

        show_feedback_logs(db)


# =========================================================
# GET COMPLETED INTERVIEWS
# =========================================================


def get_completed_interviews(db):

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
                i.status

            FROM interview_schedule i

            LEFT JOIN candidate c
                ON i.candidate_id = c.candidate_id

            WHERE i.status = 'Completed'

            ORDER BY i.interview_id DESC
        """)

        return cursor.fetchall()

    finally:

        cursor.close()


# =========================================================
# FETCH FEEDBACK
# =========================================================


def fetch_feedback(db, where_clause="", params=()):

    cursor = db.cursor(dictionary=True)

    try:

        query = """
            SELECT

                f.feedback_id,
                f.interview_id,

                f.technical_rating,
                f.communication_rating,
                f.overall_rating,

                f.feedback,
                f.recommendation,

                CONCAT(
                    COALESCE(c.first_name, ''),
                    ' ',
                    COALESCE(c.last_name, '')
                ) AS candidate_name,

                c.email,

                i.interviewer,
                i.interview_round,
                i.interview_date,
                i.interview_time

            FROM interview_feedback f

            LEFT JOIN interview_schedule i
                ON f.interview_id = i.interview_id

            LEFT JOIN candidate c
                ON i.candidate_id = c.candidate_id
        """

        if where_clause:

            query += " " + where_clause

        query += """
            ORDER BY f.feedback_id DESC
        """

        cursor.execute(query, params)

        return cursor.fetchall()

    finally:

        cursor.close()


# =========================================================
# DISPLAY FEEDBACK
# =========================================================


def display_feedback(records):

    data = []

    for row in records:

        candidate_name = (
            (row["candidate_name"] or "").strip()
            if row["candidate_name"]
            else "Interview Deleted"
        )

        data.append({

            "Feedback ID":
                row["feedback_id"],

            "Interview ID":
                row["interview_id"],

            "Candidate":
                candidate_name,

            "Email":
                row["email"] or "",

            "Interview Round":
                row["interview_round"] or "",

            "Interviewer":
                row["interviewer"] or "",

            "Interview Date":
                str(row["interview_date"]) if row["interview_date"] else "",

            "Interview Time":
                str(row["interview_time"]) if row["interview_time"] else "",

            "Technical Rating":
                row["technical_rating"],

            "Communication Rating":
                row["communication_rating"],

            "Overall Rating":
                row["overall_rating"],

            "Feedback":
                row["feedback"] or "",

            "Recommendation":
                row["recommendation"] or ""
        })

    st.dataframe(
        data,
        use_container_width=True,
        hide_index=True
    )


# =========================================================
# ADD FEEDBACK
# =========================================================


def show_add_feedback(db):
    st.subheader("➕ Add Interview Feedback")

    # ---------------------------------------------------------
    # GET ALL INTERVIEWS (बिना status = 'Completed' की पाबंदी के)
    # ---------------------------------------------------------
    try:
        cursor = db.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                i.interview_id,
                i.candidate_id,
                i.interview_round,
                i.interviewer,
                i.interview_date,
                i.interview_time,
                i.status,
                CONCAT(
                    COALESCE(c.first_name, ''),
                    ' ',
                    COALESCE(c.last_name, '')
                ) AS candidate_name,
                c.email
            FROM interview_schedule i
            LEFT JOIN candidate c
                ON i.candidate_id = c.candidate_id
            ORDER BY i.interview_id DESC
        """)

        interviews = cursor.fetchall()
        cursor.close()

    except Exception as e:
        st.error(f"Interview Load Error: {e}")
        return

    if not interviews:
        st.warning("No interviews found in the database.")
        return

    # ---------------------------------------------------------
    # INTERVIEW DROPDOWN (सभी रिकॉर्ड्स के साथ)
    # ---------------------------------------------------------
    options = {}

    for row in interviews:

        candidate_name = (
            row["candidate_name"] or "Unknown Candidate"
        ).strip()

        interview_round = (
            row["interview_round"] or "Unknown Round"
        )

        status_label = row["status"] or "Unknown"

        label = (
            f"Interview ID: {row['interview_id']} | "
            f"{candidate_name} | "
            f"{interview_round} | "
            f"Status: {status_label}"
        )

        options[label] = row["interview_id"]

    selected = st.selectbox(
        "Select Interview *",
        list(options.keys()),
        key="if_add_interview_select"
    )

    interview_id = options[selected]

    # ---------------------------------------------------------
    # SELECTED INTERVIEW DETAILS
    # ---------------------------------------------------------
    row = next(
        r for r in interviews
        if r["interview_id"] == interview_id
    )

    st.divider()

    c1, c2, c3 = st.columns(3)

    with c1:
        st.write(
            f"**Candidate:** "
            f"{(row['candidate_name'] or 'Unknown').strip()}"
        )

    with c2:
        st.write(
            f"**Email:** {row['email'] or ''}"
        )

    with c3:
        st.write(
            f"**Interviewer:** {row['interviewer'] or ''}"
        )

    st.write(
        f"**Interview Round:** {row['interview_round'] or ''} | "
        f"**Status:** {row['status'] or ''}"
    )

    # ---------------------------------------------------------
    # RATINGS
    # ---------------------------------------------------------
    st.markdown("### ⭐ Interview Evaluation")

    c1, c2, c3 = st.columns(3)

    with c1:
        technical_rating = st.selectbox(
            "Technical Rating *",
            [1, 2, 3, 4, 5],
            index=4,
            key="if_add_technical"
        )

    with c2:
        communication_rating = st.selectbox(
            "Communication Rating *",
            [1, 2, 3, 4, 5],
            index=4,
            key="if_add_communication"
        )

    with c3:
        overall_rating = st.selectbox(
            "Overall Rating *",
            [1, 2, 3, 4, 5],
            index=4,
            key="if_add_overall"
        )

    # ---------------------------------------------------------
    # FEEDBACK
    # ---------------------------------------------------------
    feedback_text = st.text_area(
        "Feedback *",
        max_chars=500,
        key="if_add_feedback_text",
        placeholder="Enter interview feedback..."
    )

    # ---------------------------------------------------------
    # RECOMMENDATION
    # ---------------------------------------------------------
    recommendation = st.selectbox(
        "Recommendation *",
        ["Selected", "Rejected", "Hold"],
        key="if_add_recommendation"
    )

    st.write("")

    # ---------------------------------------------------------
    # SAVE
    # ---------------------------------------------------------
    if st.button(
        "💾 Save Interview Feedback",
        key="if_add_save",
        use_container_width=True
    ):

        if not feedback_text.strip():
            st.error("Feedback is mandatory.")
            return

        cursor = None

        try:
            cursor = db.cursor()

            cursor.execute("""
                INSERT INTO interview_feedback
                (
                    interview_id,
                    technical_rating,
                    communication_rating,
                    overall_rating,
                    feedback,
                    recommendation
                )
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                interview_id,
                technical_rating,
                communication_rating,
                overall_rating,
                feedback_text.strip(),
                recommendation
            ))

            db.commit()
            st.success("✅ Interview Feedback added successfully!")

            for key in [
                "if_add_interview_select",
                "if_add_technical",
                "if_add_communication",
                "if_add_overall",
                "if_add_feedback_text",
                "if_add_recommendation"
            ]:
                st.session_state.pop(key, None)

            st.rerun()

        except Exception as e:
            db.rollback()
            st.error(f"❌ Insert Error: {e}")

        finally:
            if cursor is not None:
                cursor.close()

# =========================================================
# VIEW FEEDBACK
# =========================================================


def show_view_feedback(db):

    st.subheader("📋 View Interview Feedback")

    try:

        records = fetch_feedback(db)

        if not records:

            st.info(
                "No interview feedback is available."
            )

            return

        st.success(
            f"{len(records)} feedback record(s) found."
        )

        display_feedback(records)

    except Exception as e:

        st.error(
            f"View Feedback Error: {e}"
        )


# =========================================================
# UPDATE FEEDBACK
# =========================================================


def show_update_feedback(db):

    st.subheader("✏️ Update Interview Feedback")

    try:

        records = fetch_feedback(db)

        if not records:

            st.info(
                "No interview feedback is available to update."
            )

            return

        options = {}

        for row in records:

            candidate_name = (
                (row["candidate_name"] or "").strip()
                if row["candidate_name"]
                else "Interview Deleted"
            )

            label = (
                f"Feedback ID: {row['feedback_id']} | "
                f"{candidate_name} | "
                f"Interview ID: {row['interview_id']}"
            )

            options[label] = row["feedback_id"]

        selected = st.selectbox(
            "Select Feedback *",
            list(options.keys()),
            key="feedback_update_select"
        )

        feedback_id = options[selected]

        row = next(
            r
            for r in records
            if r["feedback_id"] == feedback_id
        )

        # -------------------------------------------------
        # Read-only information
        # -------------------------------------------------

        c1, c2 = st.columns(2)

        with c1:

            st.text_input(
                "Candidate",
                value=(
                    (row["candidate_name"] or "").strip()
                    if row["candidate_name"]
                    else "Interview Deleted"
                ),
                disabled=True,
                key=f"feedback_candidate_{feedback_id}"
            )

        with c2:

            st.text_input(
                "Interviewer",
                value=row["interviewer"] or "",
                disabled=True,
                key=f"feedback_interviewer_{feedback_id}"
            )

        # -------------------------------------------------
        # Ratings
        # -------------------------------------------------

        ratings = [1, 2, 3, 4, 5]

        c1, c2, c3 = st.columns(3)

        with c1:

            old_technical = row["technical_rating"]

            technical_rating = st.selectbox(
                "Technical Rating *",
                ratings,
                index=(
                    ratings.index(old_technical)
                    if old_technical in ratings
                    else 4
                ),
                key=f"feedback_technical_{feedback_id}"
            )

        with c2:

            old_communication = row["communication_rating"]

            communication_rating = st.selectbox(
                "Communication Rating *",
                ratings,
                index=(
                    ratings.index(old_communication)
                    if old_communication in ratings
                    else 4
                ),
                key=f"feedback_communication_{feedback_id}"
            )

        with c3:

            old_overall = row["overall_rating"]

            overall_rating = st.selectbox(
                "Overall Rating *",
                ratings,
                index=(
                    ratings.index(old_overall)
                    if old_overall in ratings
                    else 4
                ),
                key=f"feedback_overall_{feedback_id}"
            )

        # -------------------------------------------------
        # Feedback
        # -------------------------------------------------

        feedback_text = st.text_area(
            "Feedback *",
            value=row["feedback"] or "",
            max_chars=500,
            key=f"feedback_text_{feedback_id}"
        )

        # -------------------------------------------------
        # Recommendation
        # -------------------------------------------------

        recommendations = [
            "Selected",
            "Rejected",
            "Hold"
        ]

        old_recommendation = row["recommendation"]

        if old_recommendation not in recommendations:

            old_recommendation = "Hold"

        recommendation = st.selectbox(
            "Recommendation *",
            recommendations,
            index=recommendations.index(
                old_recommendation
            ),
            key=f"feedback_recommendation_{feedback_id}"
        )

        # -------------------------------------------------
        # UPDATE
        # -------------------------------------------------

        if st.button(
            "💾 Update Feedback",
            key=f"feedback_update_save_{feedback_id}",
            use_container_width=True
        ):

            if not feedback_text.strip():

                st.error(
                    "Feedback is mandatory."
                )

                return

            cursor = db.cursor()

            try:

                cursor.execute("""
                    UPDATE interview_feedback

                    SET
                        technical_rating = %s,
                        communication_rating = %s,
                        overall_rating = %s,
                        feedback = %s,
                        recommendation = %s

                    WHERE feedback_id = %s
                """, (
                    technical_rating,
                    communication_rating,
                    overall_rating,
                    feedback_text.strip(),
                    recommendation,
                    feedback_id
                ))

                db.commit()

                st.success(
                    f"Feedback ID {feedback_id} updated successfully."
                )

                st.rerun()

            except Exception as e:

                db.rollback()

                st.error(
                    f"Update Database Error: {e}"
                )

            finally:

                cursor.close()

    except Exception as e:

        st.error(
            f"Update Feedback Error: {e}"
        )


# =========================================================
# DELETE FEEDBACK
# =========================================================


def show_delete_feedback(db):

    st.subheader("🗑️ Delete Interview Feedback")

    try:

        records = fetch_feedback(db)

        if not records:

            st.info(
                "No interview feedback is available to delete."
            )

            return

        options = {}

        for row in records:

            candidate_name = (
                (row["candidate_name"] or "").strip()
                if row["candidate_name"]
                else "Interview Deleted"
            )

            label = (
                f"Feedback ID: {row['feedback_id']} | "
                f"{candidate_name} | "
                f"Interview ID: {row['interview_id']}"
            )

            options[label] = row["feedback_id"]

        selected = st.selectbox(
            "Select Feedback to Delete *",
            list(options.keys()),
            key="feedback_delete_select"
        )

        feedback_id = options[selected]

        row = next(
            r
            for r in records
            if r["feedback_id"] == feedback_id
        )

        st.write(
            f"**Feedback ID:** {feedback_id}"
        )

        st.write(
            f"**Candidate:** "
            f"{(row['candidate_name'] or 'Interview Deleted').strip()}"
        )

        st.write(
            f"**Recommendation:** "
            f"{row['recommendation'] or ''}"
        )

        st.write(
            f"**Feedback:** "
            f"{row['feedback'] or ''}"
        )

        st.warning(
            "This action permanently deletes the feedback record."
        )

        confirm = st.checkbox(
            "I confirm that I want to permanently delete this feedback.",
            key=f"feedback_delete_confirm_{feedback_id}"
        )

        if st.button(
            "🗑️ Delete Feedback",
            key=f"feedback_delete_execute_{feedback_id}",
            use_container_width=True
        ):

            if not confirm:

                st.error(
                    "Please confirm deletion first."
                )

                return

            cursor = db.cursor()

            try:

                cursor.execute("""
                    DELETE FROM interview_feedback
                    WHERE feedback_id = %s
                """, (
                    feedback_id,
                ))

                db.commit()

                st.success(
                    f"Feedback ID {feedback_id} deleted successfully."
                )

                st.rerun()

            except Exception as e:

                db.rollback()

                st.error(
                    f"Delete Database Error: {e}"
                )

            finally:

                cursor.close()

    except Exception as e:

        st.error(
            f"Delete Feedback Error: {e}"
        )


# =========================================================
# SEARCH FEEDBACK
# =========================================================


def show_search_feedback(db):

    st.subheader("🔍 Search Interview Feedback")

    search_text = st.text_input(
        "Search",
        placeholder=(
            "Candidate / Email / Interviewer / "
            "Recommendation / Feedback"
        ),
        key="feedback_search_input"
    )

    if st.button(
        "🔍 Search",
        key="feedback_search_execute",
        use_container_width=True
    ):

        if not search_text.strip():

            st.warning(
                "Please enter a search value."
            )

            return

        value = f"%{search_text.strip()}%"

        try:

            records = fetch_feedback(
                db,

                """
                WHERE

                    CONCAT(
                        COALESCE(c.first_name, ''),
                        ' ',
                        COALESCE(c.last_name, '')
                    ) LIKE %s

                    OR COALESCE(c.email, '') LIKE %s

                    OR COALESCE(i.interviewer, '') LIKE %s

                    OR COALESCE(f.recommendation, '') LIKE %s

                    OR COALESCE(f.feedback, '') LIKE %s
                """,

                (
                    value,
                    value,
                    value,
                    value,
                    value
                )
            )

            if not records:

                st.info(
                    "No interview feedback was found."
                )

                return

            st.success(
                f"{len(records)} feedback record(s) found."
            )

            display_feedback(records)

        except Exception as e:

            st.error(
                f"Search Database Error: {e}"
            )


# =========================================================
# LOGS
# =========================================================


def show_feedback_logs(db):

    st.subheader("📜 Interview Feedback Logs")

    tab1, tab2 = st.tabs(
        [
            "📊 Current Feedback",
            "🔢 Summary"
        ]
    )

    # =====================================================
    # CURRENT FEEDBACK
    # =====================================================

    with tab1:

        try:

            records = fetch_feedback(db)

            if not records:

                st.info(
                    "No interview feedback records are available."
                )

            else:

                display_feedback(records)

        except Exception as e:

            st.error(
                f"Feedback Logs Error: {e}"
            )

    # =====================================================
    # SUMMARY
    # =====================================================

    with tab2:

        try:

            cursor = db.cursor(dictionary=True)

            try:

                cursor.execute("""
                    SELECT
                        recommendation,
                        COUNT(*) AS total

                    FROM interview_feedback

                    GROUP BY recommendation

                    ORDER BY recommendation
                """)

                summary = cursor.fetchall()

            finally:

                cursor.close()

            if summary:

                st.dataframe(
                    summary,
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.info(
                    "No feedback summary is available."
                )

        except Exception as e:

            st.error(
                f"Feedback Summary Error: {e}"
            )