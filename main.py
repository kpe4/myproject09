
from flask import Flask, request, session, redirect, url_for, render_template
from database import Database

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'

db = Database('localhost', 'root', 'admin', 'college2db')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')

        user = db.get_user(username)

        if not user:
            return render_template('login.html', error='Неверное имя пользователя')

        if user['user_password'] != password:
            return render_template('login.html', error='Неверный пароль')

        session['username'] = username
        return redirect(url_for('profile'))

    return render_template('login.html')


@app.route('/profile')
def profile():
    current_user = session.get('username')

    if current_user:
        user = db.get_user(current_user)
    else:
        user = None

    if not user:
        return redirect(url_for('login'))

    return render_template('profile.html', user=user)


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


@app.route('/')
def index():
    return redirect(url_for('login'))


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000)
