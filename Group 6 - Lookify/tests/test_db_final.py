import mysql.connector

passwords = ['NewPassword123', 'root@123', 'root123', 'root', 'admin123', '']
found = False

for p in passwords:
    try:
        conn = mysql.connector.connect(
            host='localhost',
            user='root',
            password=p,
            database='lookify_db'
        )
        print(f"MATCH FOUND: '{p}'")
        conn.close()
        found = True
        break
    except mysql.connector.Error as err:
        print(f"Failed '{p}': {err}")

if not found:
    print("No matching password found. Checking if database exists...")
    try:
        conn = mysql.connector.connect(
            host='localhost',
            user='root',
            password='NewPassword123'
        )
        cursor = conn.cursor()
        cursor.execute("SHOW DATABASES")
        dbs = [db[0] for db in cursor.fetchall()]
        print(f"Connected to MySQL. Available databases: {dbs}")
        conn.close()
    except Exception as e:
        print(f"Could not even connect to MySQL with 'NewPassword123': {e}")
