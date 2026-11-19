import pymysql

conn = pymysql.connect(
    host='localhost',
    user='root',
    password='admin',
    port=3306,
    database='flask_auth'
)

cursor = conn.cursor()

# Проверить структуру таблицы
cursor.execute("DESCRIBE users")
columns = cursor.fetchall()
print("=== Таблица users ===")
for col in columns:
    print(f"  {col[0]}: {col[1]}")

# Получить всех пользователей
cursor.execute("SELECT * FROM users")
users = cursor.fetchall()
print("\n=== Пользователи в таблице ===")
if users:
    for user in users:
        print(f"  ID: {user['id']}, Имя: '{user['user_name']}', Пароль: '{user['user_password']}'")
else:
    print("  (пусто)")

conn.close()
