import sys
sys.stdout.reconfigure(encoding='utf-8') if hasattr(sys.stdout, 'reconfigure') else None

import pymysql
conn = pymysql.connect(host='localhost', user='root', password='admin', port=3306, database='flask_auth')
cursor = conn.cursor()
cursor.execute("DESCRIBE users")
columns = cursor.fetchall()
print("=== Users Table Columns ===")
for col in columns:
    print(f"  {col[0]}: {col[1]}")

# Use dict cursor to get column names
cursor.execute("SELECT * FROM users")
rows = cursor.fetchall()
col_names = [d[0] for d in cursor.description]

print("\n=== Users in table ===")
if rows:
    for row in rows:
        # Create dict from row using column names
        user_dict = {name: value for name, value in zip(col_names, row)}
        print(f"  ID: {user_dict['id']}, Username: '{user_dict['user_name']}', Password: '{user_dict['user_password']}'")
else:
    print("  (empty)")

conn.close()
