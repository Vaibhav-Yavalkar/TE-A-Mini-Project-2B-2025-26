import mysql.connector

passwords = ['NewPassword123', 'root@123', 'root123', 'root', 'admin123', '']
for p in passwords:
    try:
        conn = mysql.connector.connect(
            host='localhost',
            user='root',
            password=p
        )
        print(f"PASSWORD MATCH: '{p}'")
        cursor = conn.cursor()
        cursor.execute("SHOW DATABASES")
        dbs = [db[0] for db in cursor.fetchall()]
        print(f"Databases: {dbs}")
        conn.close()
        break
    except Exception as e:
        print(f"Failed '{p}': {e}")
