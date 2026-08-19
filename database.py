import mysql.connector
from mysql.connector import Error


# =========================================================
# DATABASE CONFIGURATION
# =========================================================

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "rahul@12345",          # MySQL password ho to yahan likho
    "database": "enterprise_hrms",
    "port": 3306
}


# =========================================================
# GET DATABASE CONNECTION
# =========================================================

def get_connection():
    try:
        connection = mysql.connector.connect(**DB_CONFIG)

        if connection.is_connected():
            return connection

    except Error as e:
        print("Database connection error:", e)

    return None


# =========================================================
# TEST CONNECTION
# =========================================================

def test_connection():
    connection = get_connection()

    if connection:
        print("MySQL connection successful!")
        connection.close()
        return True

    print("MySQL connection failed!")
    return False


# =========================================================
# GET EMPLOYEE COUNT
# =========================================================

def get_employee_count():

    connection = get_connection()

    if connection is None:
        return 0

    try:
        cursor = connection.cursor()

        query = """
            SELECT COUNT(*)
            FROM employee
        """

        cursor.execute(query)

        result = cursor.fetchone()

        return result[0] if result else 0

    except Error as e:

        print("Employee count error:", e)

        return 0

    finally:

        try:
            cursor.close()
            connection.close()
        except:
            pass


# =========================================================
# GET ALL EMPLOYEES
# =========================================================

def get_all_employees():

    connection = get_connection()

    if connection is None:
        return []

    try:

        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                employee_id,
                employee_code,
                first_name,
                last_name,
                email,
                mobile_no,
                hire_date,
                salary,
                status
            FROM employee
            ORDER BY employee_id DESC
        """

        cursor.execute(query)

        return cursor.fetchall()

    except Error as e:

        print("Employee fetch error:", e)

        return []

    finally:

        try:
            cursor.close()
            connection.close()
        except:
            pass


# =========================================================
# MAIN TEST
# =========================================================

if __name__ == "__main__":
    test_connection()