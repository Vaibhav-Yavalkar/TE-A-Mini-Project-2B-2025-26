import mysql.connector

try:
    print("Attempting to connect with 'Lookifyfashion121@' as password...")
    conn = mysql.connector.connect(
        host='localhost',
        user='root',
        password='Lookifyfashion121@',
        database='lookify_db'
    )
    print("Connection successful with password 'Lookifyfashion121@'!")
    conn.close()
except mysql.connector.Error as err:
    print(f"Password 'Lookifyfashion121@' failed: {err}")
