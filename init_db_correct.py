import pymysql

# Подключение к MySQL
conn = pymysql.connect(
    host='localhost',
    user='root',
    password='admin',
    port=3306,
    charset='utf8mb4'
)

cursor = conn.cursor()

# Проверить и создать базу flask_auth
try:
    cursor.execute("SHOW DATABASES LIKE 'flask_auth'")
    result = cursor.fetchone()
    
    if not result:
        print("Creating database flask_auth...")
        conn.commit()
        cursor.execute("CREATE DATABASE flask_auth")
        conn.commit()
        print("Database flask_auth created successfully")
    else:
        print("Database flask_auth already exists")
except Exception as e:
    print(f"Error creating database: {e}")
finally:
    cursor.close()

# Подключение к созданной базе
conn2 = pymysql.connect(
    host='localhost',
    user='root',
    password='admin',
    port=3306,
    database='flask_auth',
    charset='utf8mb4'
)

cursor2 = conn2.cursor()

# Проверить и создать таблицу users с ПРАВИЛЬНЫМИ столбцами
try:
    cursor2.execute("SHOW TABLES LIKE 'users'")
    result = cursor2.fetchone()
    
    if not result:
        print("Creating table users with correct schema...")
        cursor2.execute("""
            CREATE TABLE users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_name VARCHAR(64) NOT NULL UNIQUE,
                user_password VARCHAR(255) NOT NULL
            )
        """)
        conn2.commit()
        print("Table users created successfully with columns: id, user_name, user_password")
    else:
        # Таблица уже существует - проверим структуру
        cursor2.execute("DESCRIBE users")
        rows = cursor2.fetchall()
        print("Current table structure:")
        for row in rows:
            print(f"  {row['Field']}: {row['Type']}")
        
        # Если колонка user_password отсутствует, переименуем password в user_password
        field_names = [row['Field'] for row in rows]
        if 'password' in field_names and 'user_password' not in field_names:
            print("Renaming column 'password' to 'user_password'...")
            cursor2.execute("ALTER TABLE users CHANGE COLUMN password user_password user_password")
            conn2.commit()
            print("Column renamed successfully")
        else:
            print("Table structure is correct (has user_password column)")
except Exception as e:
    print(f"Error checking/altering table: {e}")

# Добавить тестового пользователя (если нет)
try:
    cursor2.execute("SELECT COUNT(*) FROM users WHERE user_name = 'Vladimir Putin'")
    count = cursor2.fetchone()[0]
    
    if count == 0:
        print("Adding test user...")
        cursor2.execute("""
            INSERT INTO users (user_name, user_password) 
            VALUES (%s, %s)
        """, ('Vladimir Putin', '123456789'))
        conn2.commit()
        print("Test user Vladimir Putin added successfully")
    else:
        print("Test user already exists")
except Exception as e:
    print(f"Error adding user: {e}")

conn2.close()
conn.close()

print("Database initialization complete!")
