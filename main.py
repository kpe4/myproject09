from flask import Flask, request, session
from markupsafe import escape
from flask import abort, redirect, url_for
from flask import render_template
from database import Database

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # For session support

# Initialize database instance
db = Database('localhost', 'root', 'admin', 'flask_auth')
db.connect()

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        return login_post()
    else:
        return login_get()

def login_get():
    """Render login form"""
    return render_template('login.html')

def login_post():
    """Handle login submission"""
    username = request.form.get('username', '')
    password = request.form.get('password', '')
    
    # Get user from database - use the global db instance
    user = db.get_user(username)
    
    if not user:
        error = "Неверное имя пользователя"
        return render_template('login.html', error=error)
    
    # Check password
    if not user['user_password'] == password:
        error = "Неверный пароль"
        return render_template('login.html', error=error)
    
    # Login successful - store in session and redirect to profile
    session['username'] = username
    return redirect(url_for('profile'))

@app.route('/profile')
def profile():
    """Show user profile"""
    current_user = session.get('username')
    if current_user:
        user = db.get_user(current_user)
    else:
        # Fallback to Vladimir Putin for demo purposes
        user = db.get_user('Vladimir Putin')
    return render_template('profile.html', user=user)

@app.route('/logout')
def logout():
    """Log out user"""
    session.clear()
    return redirect(url_for('login'))

@app.route('/')
def index():
    """Redirect to login page"""
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=15000)
