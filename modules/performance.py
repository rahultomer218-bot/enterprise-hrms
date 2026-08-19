import streamlit as st
import pandas as pd
from datetime import datetime
import mysql.connector

def show_performance_module(db_connection):
    st.markdown("## 📊 Performance Management")
    st.caption("Employee Review, Appraisal & Performance History")
    
    # Session state for top tab selection
    if "perf_tab" not in st.session_state:
        st.session_state.perf_tab = "Records"

    # Action Toolbar Buttons (Matching HRMS UI Style)
    col1, col2, col3, col4, col5, col6, col7 = st.columns(7)
    
    with col1:
        if st.button("➕ Add Review", use_container_width=True):
            st.session_state.perf_tab = "Add"
    with col2:
        if st.button("✏️ Update Review", use_container_width=True):
            st.session_state.perf_tab = "Update"
    with col3:
        if st.button("❌ Delete Review", use_container_width=True):
            st.session_state.perf_tab = "Delete"
    with col4:
        if st.button("📋 Performance Records", use_container_width=True):
            st.session_state.perf_tab = "Records"
    with col5:
        if st.button("📜 History Logs", use_container_width=True):
            st.session_state.perf_tab = "History"
    with col6:
        if st.button("🗑️ Deleted Backup", use_container_width=True):
            st.session_state.perf_tab = "Backup"
    with col7:
        if st.button("🔄 Refresh", use_container_width=True):
            st.cache_data.clear()
            st.rerun()

    st.markdown("---")

    # -------------------------------------------------------------
    # TAB: PERFORMANCE RECORDS
    # -------------------------------------------------------------
    if st.session_state.perf_tab == "Records":
        st.subheader("📋 Performance Records")
        
        search_query = st.text_input(
            "🔍 Search Reviews",
            placeholder="Search by Employee ID, Reviewer, or Status..."
        )
        
        cursor = db_connection.cursor(dictionary=True)
        query = """
            SELECT p.*, e.first_name, e.last_name 
            FROM employee_performance p
            LEFT JOIN employee e ON p.employee_id = e.employee_id
            ORDER BY p.review_id DESC
        """
        cursor.execute(query)
        data = cursor.fetchall()
        
        if data:
            df = pd.DataFrame(data)
            
            if search_query:
                df = df[
                    df['reviewer'].str.contains(
                        search_query,
                        case=False,
                        na=False
                    ) |
                    df['status'].str.contains(
                        search_query,
                        case=False,
                        na=False
                    )
                ]

            # Custom Function for Status Highlighting
            def highlight_status(val):
                val_str = str(val).lower().strip()
                
                if val_str in ['appoved', 'approved']:
                    return 'background-color: #d4edda; color: #155724; font-weight: bold;'
                elif val_str == 'pending':
                    return 'background-color: #f8d7da; color: #721c24; font-weight: bold;'
                elif val_str == 'rejected':
                    return 'background-color: #ff4d4d; color: #ffffff; font-weight: bold;'
                
                return ''

            # Apply styling to the 'status' column
            styled_df = df.style.map(
                highlight_status,
                subset=['status']
            )
            
            st.dataframe(
                styled_df,
                use_container_width=True
            )
        else:
            st.info("No performance records found.")

    # -------------------------------------------------------------
    # TAB: HISTORY LOGS
    # -------------------------------------------------------------
    elif st.session_state.perf_tab == "History":
        st.subheader("📜 Performance Action History")
        
        cursor = db_connection.cursor(dictionary=True)
        query = "SELECT * FROM performance_history ORDER BY history_id DESC"
        cursor.execute(query)
        history_data = cursor.fetchall()
        
        if history_data:
            st.dataframe(
                pd.DataFrame(history_data),
                use_container_width=True
            )
        else:
            st.info("No audit history logged yet.")

    # -------------------------------------------------------------
    # TAB: ADD REVIEW
    # -------------------------------------------------------------
    elif st.session_state.perf_tab == "Add":
        st.subheader("➕ Create New Performance Review")
        
        with st.form("add_performance_form"):
            emp_id = st.number_input(
                "Employee ID",
                min_value=1,
                step=1
            )
            
            review_period = st.selectbox(
                "Review Period",
                ["Q1", "Q2", "Q3", "Q4", "Annual 2026"]
            )
            
            review_date = st.date_input(
                "Review Date",
                datetime.now()
            )
            
            reviewer = st.text_input("Reviewer Name")
            
            rating = st.slider(
                "Rating (1-5)",
                1,
                5,
                3
            )
            
            goal_achieved = st.number_input(
                "Goal Achieved (%)",
                0,
                100,
                80
            )
            
            strength = st.text_input("Strength")
            weakness = st.text_input("Weakness")
            
            promotion = st.selectbox(
                "Promotion Recommended?",
                ["no", "yes"]
            )
            
            increment = st.number_input(
                "Increment Percentage (%)",
                0.0,
                100.0,
                5.0
            )
            
            status = st.selectbox(
                "Status",
                ["pending", "appoved", "rejected"]
            )
            
            remarks = st.text_area("Remarks")
            
            submitted = st.form_submit_button("Submit Review")
            
            if submitted:
                # SQL Trigger Rule Validation Check
                if rating <= 3 and (
                    not remarks or remarks.strip() == ""
                ):
                    st.error(
                        "⚠️ Error: Remarks are required when the rating is 3 or below."
                    )
                else:
                    try:
                        cursor = db_connection.cursor()
                        
                        sql_perf = """
                            INSERT INTO employee_performance 
                            (
                                employee_id,
                                review_period,
                                review_date,
                                reviewer,
                                rating,
                                goal_achieved, 
                                strength,
                                weakness,
                                promotion_recommended,
                                increment_percentage,
                                status,
                                remarks
                            )
                            VALUES
                            (
                                %s, %s, %s, %s, %s, %s,
                                %s, %s, %s, %s, %s, %s
                            )
                        """
                        
                        cursor.execute(
                            sql_perf,
                            (
                                emp_id,
                                review_period,
                                review_date,
                                reviewer,
                                rating, 
                                goal_achieved,
                                strength,
                                weakness,
                                promotion,
                                increment,
                                status,
                                remarks
                            )
                        )
                        
                        db_connection.commit()
                        
                        new_review_id = cursor.lastrowid
                        
                        # Add action to history log
                        sql_hist = """
                            INSERT INTO performance_history
                            (
                                review_id,
                                employee_id,
                                action_type,
                                action_date
                            )
                            VALUES (%s, %s, %s, %s)
                        """
                        
                        cursor.execute(
                            sql_hist,
                            (
                                new_review_id,
                                emp_id,
                                "REVIEW_CREATED",
                                datetime.now()
                            )
                        )
                        
                        db_connection.commit()
                        
                        st.success(
                            f"Performance Review #{new_review_id} created successfully!"
                        )
                        
                    except mysql.connector.Error as err:
                        st.error(f"Database Error: {err}")

    # -------------------------------------------------------------
    # TAB: UPDATE REVIEW
    # -------------------------------------------------------------
    elif st.session_state.perf_tab == "Update":
        st.subheader("✏️ Update Existing Performance Review")
        
        cursor = db_connection.cursor(dictionary=True)
        
        cursor.execute(
            """
            SELECT review_id, employee_id, review_period
            FROM employee_performance
            ORDER BY review_id DESC
            """
        )
        
        reviews = cursor.fetchall()
        
        if not reviews:
            st.warning(
                "No performance records are available for update."
            )
        else:
            review_options = {
                f"Review ID: {r['review_id']} "
                f"(Employee ID: {r['employee_id']} - {r['review_period']})":
                r['review_id']
                for r in reviews
            }
            
            selected_label = st.selectbox(
                "Select the Review you want to update:",
                list(review_options.keys())
            )
            
            selected_review_id = review_options[selected_label]
            
            cursor.execute(
                "SELECT * FROM employee_performance WHERE review_id = %s",
                (selected_review_id,)
            )
            
            record = cursor.fetchone()
            
            if record:
                with st.form("update_performance_form"):
                    col_a, col_b = st.columns(2)
                    
                    with col_a:
                        emp_id = st.number_input(
                            "Employee ID",
                            value=int(record['employee_id']),
                            min_value=1
                        )
                        
                        review_period = st.text_input(
                            "Review Period",
                            value=str(record['review_period'] or '')
                        )
                        
                        reviewer = st.text_input(
                            "Reviewer Name",
                            value=str(record['reviewer'] or '')
                        )
                        
                        rating = st.slider(
                            "Rating (1-5)",
                            1,
                            5,
                            int(record['rating'] or 3)
                        )
                        
                        goal_achieved = st.number_input(
                            "Goal Achieved (%)",
                            0,
                            100,
                            int(record['goal_achieved'] or 0)
                        )
                        
                    with col_b:
                        strength = st.text_input(
                            "Strength",
                            value=str(record['strength'] or '')
                        )
                        
                        weakness = st.text_input(
                            "Weakness",
                            value=str(record['weakness'] or '')
                        )
                        
                        promo_idx = (
                            1
                            if record['promotion_recommended'] == 'yes'
                            else 0
                        )
                        
                        promotion = st.selectbox(
                            "Promotion Recommended?",
                            ["no", "yes"],
                            index=promo_idx
                        )
                        
                        increment = st.number_input(
                            "Increment (%)",
                            0.0,
                            100.0,
                            float(record['increment_percentage'] or 0.0)
                        )
                        
                        status_list = [
                            "pending",
                            "appoved",
                            "rejected"
                        ]
                        
                        status_idx = (
                            status_list.index(record['status'])
                            if record['status'] in status_list
                            else 0
                        )
                        
                        status = st.selectbox(
                            "Status",
                            status_list,
                            index=status_idx
                        )

                    remarks = st.text_area(
                        "Remarks",
                        value=str(record['remarks'] or '')
                    )
                    
                    update_btn = st.form_submit_button(
                        "Update Record"
                    )
                    
                    if update_btn:
                        # Validation Check for Rating <= 3
                        if rating <= 3 and (
                            not remarks or remarks.strip() == ""
                        ):
                            st.error(
                                "⚠️ Error: Remarks are required when the rating is 3 or below."
                            )
                        else:
                            try:
                                update_cursor = db_connection.cursor()
                                
                                sql_update = """
                                    UPDATE employee_performance 
                                    SET employee_id=%s,
                                        review_period=%s,
                                        reviewer=%s,
                                        rating=%s, 
                                        goal_achieved=%s,
                                        strength=%s,
                                        weakness=%s,
                                        promotion_recommended=%s, 
                                        increment_percentage=%s,
                                        status=%s,
                                        remarks=%s
                                    WHERE review_id=%s
                                """
                                
                                update_cursor.execute(
                                    sql_update,
                                    (
                                        emp_id,
                                        review_period,
                                        reviewer,
                                        rating, 
                                        goal_achieved,
                                        strength,
                                        weakness,
                                        promotion,
                                        increment,
                                        status,
                                        remarks,
                                        selected_review_id
                                    )
                                )
                                
                                db_connection.commit()
                                
                                # History Log Insert
                                sql_hist = """
                                    INSERT INTO performance_history
                                    (
                                        review_id,
                                        employee_id,
                                        action_type,
                                        action_date
                                    )
                                    VALUES (%s, %s, %s, %s)
                                """
                                
                                update_cursor.execute(
                                    sql_hist,
                                    (
                                        selected_review_id,
                                        emp_id,
                                        "REVIEW_UPDATED",
                                        datetime.now()
                                    )
                                )
                                
                                db_connection.commit()
                                
                                st.success(
                                    f"Review #{selected_review_id} updated successfully!"
                                )
                                
                            except mysql.connector.Error as err:
                                st.error(f"Database Error: {err}")

       # -------------------------------------------------------------
    # TAB: DELETE REVIEW
    # -------------------------------------------------------------
    elif st.session_state.perf_tab == "Delete":
        st.subheader("❌ Delete Performance Review")

        # ---------------------------------------------------------
        # 1. LOAD AVAILABLE PERFORMANCE REVIEWS
        # ---------------------------------------------------------
        cursor = None

        try:
            cursor = db_connection.cursor(dictionary=True)

            cursor.execute("""
                SELECT
                    review_id,
                    employee_id,
                    review_period,
                    reviewer
                FROM employee_performance
                ORDER BY review_id DESC
            """)

            reviews = cursor.fetchall()

        except mysql.connector.Error as err:
            st.error(f"Database Error: {err}")
            reviews = []

        finally:
            if cursor is not None:
                cursor.close()

        # ---------------------------------------------------------
        # 2. CHECK WHETHER RECORDS EXIST
        # ---------------------------------------------------------
        if not reviews:

            st.warning(
                "No performance records are available for deletion."
            )

        else:

            # -----------------------------------------------------
            # 3. CREATE REVIEW SELECTION LIST
            # -----------------------------------------------------
            review_options = {
                f"Review ID: {r['review_id']} "
                f"(Employee ID: {r['employee_id']} - {r['review_period']})":
                r['review_id']
                for r in reviews
            }

            selected_label = st.selectbox(
                "Select the Review you want to delete:",
                list(review_options.keys()),
                key="delete_review_selection"
            )

            selected_review_id = review_options[selected_label]

            # -----------------------------------------------------
            # 4. LOAD SELECTED REVIEW
            # -----------------------------------------------------
            cursor = None
            record = None

            try:
                cursor = db_connection.cursor(dictionary=True)

                cursor.execute(
                    """
                    SELECT *
                    FROM employee_performance
                    WHERE review_id = %s
                    """,
                    (selected_review_id,)
                )

                record = cursor.fetchone()

            except mysql.connector.Error as err:
                st.error(f"Database Error: {err}")

            finally:
                if cursor is not None:
                    cursor.close()

            # -----------------------------------------------------
            # 5. DISPLAY SELECTED REVIEW
            # -----------------------------------------------------
            if record:

                st.warning(
                    f"⚠️ Are you sure you want to delete "
                    f"Review ID #{selected_review_id}? "
                    "A backup copy will be created before deletion."
                )

                col1, col2, col3 = st.columns(3)

                with col1:
                    st.write(
                        f"**Employee ID:** {record['employee_id']}"
                    )

                with col2:
                    st.write(
                        f"**Reviewer:** {record['reviewer']}"
                    )

                with col3:
                    st.write(
                        f"**Rating:** {record['rating']}"
                    )

                # -------------------------------------------------
                # 6. DELETE BUTTON
                # -------------------------------------------------
                delete_clicked = st.button(
                    "🗑️ Confirm Delete",
                    type="primary",
                    key=f"confirm_delete_review_{selected_review_id}",
                    use_container_width=True
                )

                if delete_clicked:

                    del_cursor = None

                    try:

                        # -------------------------------------------------
                        # CREATE DATABASE CURSOR
                        # -------------------------------------------------
                        del_cursor = db_connection.cursor()

                        current_time = datetime.now().strftime(
                            "%Y-%m-%d %H:%M:%S"
                        )

                        # -------------------------------------------------
                        # 7. BACKUP THE PERFORMANCE RECORD
                        # -------------------------------------------------
                        sql_backup = """
                            INSERT INTO deleted_performance_backup
                            (
                                employee_id,
                                review_period,
                                review_date,
                                reviewer,
                                rating,
                                goal_achieved,
                                strength,
                                weakness,
                                promotion_recommended,
                                increment_percentage,
                                status,
                                deleted_at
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
                                %s,
                                %s
                            )
                        """

                        del_cursor.execute(
                            sql_backup,
                            (
                                record['employee_id'],
                                record['review_period'],
                                record['review_date'],
                                record['reviewer'],
                                record['rating'],
                                record['goal_achieved'],
                                record['strength'],
                                record['weakness'],
                                record['promotion_recommended'],
                                record['increment_percentage'],
                                record['status'],
                                current_time
                            )
                        )

                        # -------------------------------------------------
                        # 8. DELETE FROM ACTIVE PERFORMANCE TABLE
                        # -------------------------------------------------
                        del_cursor.execute(
                            """
                            DELETE FROM employee_performance
                            WHERE review_id = %s
                            """,
                            (selected_review_id,)
                        )

                        # -------------------------------------------------
                        # 9. CHECK WHETHER DELETE ACTUALLY HAPPENED
                        # -------------------------------------------------
                        deleted_rows = del_cursor.rowcount

                        if deleted_rows == 0:

                            db_connection.rollback()

                            st.error(
                                f"Review #{selected_review_id} could not be deleted because the record was not found."
                            )

                        else:

                            # -------------------------------------------------
                            # 10. COMMIT TRANSACTION
                            # -------------------------------------------------
                            db_connection.commit()

                            st.success(
                                f"Review #{selected_review_id} was successfully deleted and backed up."
                            )

                            # -------------------------------------------------
                            # 11. REFRESH PAGE
                            # -------------------------------------------------
                            st.rerun()

                    except mysql.connector.Error as err:

                        db_connection.rollback()

                        st.error(
                            f"Database Error: {err}"
                        )

                    except Exception as err:

                        db_connection.rollback()

                        st.error(
                            f"Unexpected Error: {err}"
                        )

                    finally:

                        if del_cursor is not None:
                            del_cursor.close()


    # -------------------------------------------------------------
    # TAB: DELETED BACKUP
    # -------------------------------------------------------------
    elif st.session_state.perf_tab == "Backup":

        st.subheader("🗑️ Deleted Performance Backup")

        cursor = None

        try:

            cursor = db_connection.cursor(dictionary=True)

            cursor.execute(
                """
                SELECT *
                FROM deleted_performance_backup
                ORDER BY back_up_id DESC
                """
            )

            backup_data = cursor.fetchall()

        except mysql.connector.Error as err:

            st.error(
                f"Database Error: {err}"
            )

            backup_data = []

        finally:

            if cursor is not None:
                cursor.close()

        # ---------------------------------------------------------
        # DISPLAY BACKUP RECORDS
        # ---------------------------------------------------------
        if backup_data:

            st.dataframe(
                pd.DataFrame(backup_data),
                use_container_width=True
            )

        else:

            st.info(
                "No deleted performance records are available in the backup."
            )