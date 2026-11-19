
import pymysql
import pymysql.cursors


class Database():
    def __init__(self, host, user, password, database):
        try:
            self.connection = pymysql.connect(
                host=host,
                user=user,
                password=password,
                database=database,
                cursorclass=pymysql.cursors.DictCursor
            )
        except Exception as e:
            print(f"Database connection error: {e}")
            raise

    def get_user(self, username):
        try:
            with self.connection.cursor() as cursor:
                sql = 'SELECT * FROM users WHERE user_name = %s'
                cursor.execute(sql, (username,))
                user = cursor.fetchone()
            return user
        except Exception as e:
            print(f"Error getting user {username}: {e}")
            return None
