import pymysql


class Database:
    def __init__(self, host, user, password, database):
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.cursorclass = pymysql.cursors.DictCursor
        self.connection = None
    
    def connect(self):
        """Establish connection to database"""
        try:
            self.connection = pymysql.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                cursorclass=self.cursorclass
            )
            return True
        except Exception as e:
            print(f"Connection error: {e}")
            return False
    
    def close(self):
        """Close the database connection"""
        if self.connection:
            self.connection.close()
    
    def get_user(self, username):
        """Get user by username, returns record or None"""
        try:
            cursor = self.connection.cursor()
            sql = 'SELECT * FROM users WHERE user_name = %s'
            cursor.execute(sql, (username,))
            result = cursor.fetchone()
            cursor.close()
            return result
        except Exception as e:
            print(f"Error getting user: {e}")
            return None
    
    def insert_users(self, username, password):
        """Insert a new user"""
        try:
            cursor = self.connection.cursor()
            sql = 'INSERT INTO users (user_name, user_password) VALUES (%s, %s)'
            cursor.execute(sql, (username, password))
            self.connection.commit()
            cursor.close()
            return cursor.lastrowid
        except Exception as e:
            print(f"Error inserting user: {e}")
            return None
    
    def select_users(self):
        """Select all users"""
        try:
            cursor = self.connection.cursor()
            sql = 'SELECT * FROM users'
            cursor.execute(sql)
            results = cursor.fetchall()
            cursor.close()
            return results
        except Exception as e:
            print(f"Error selecting users: {e}")
            return None
    
    def login(self, username, password):
        """Check user credentials for login"""
        user = self.get_user(username)
        if user and user['user_password'] == password:
            return True
        return False
