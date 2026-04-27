import mysql.connector

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'NewPassword123',
    'database': 'lookify_db'
}

try:
    print(f"Attempting to connect to MySQL with config: {db_config}")
    conn = mysql.connector.connect(**db_config)
    print("Connection successful!")
    conn.close()
except mysql.connector.Error as err:
    print(f"Connection failed: {err}")
except Exception as e:
    print(f"An unexpected error occurred: {e}")
