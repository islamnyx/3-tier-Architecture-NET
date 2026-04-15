from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_mysqldb import MySQL
import MySQLdb.cursors
import bcrypt
import re
import os
from datetime import timedelta
from functools import wraps

app = Flask(__name__)

# ─── SECURITY CONFIG ──────────────────────────────────────────────────────────
app.secret_key = os.urandom(24)          # random key each restart (use env var in production)
app.permanent_session_lifetime = timedelta(minutes=30)

# ─── DATABASE CONFIG ──────────────────────────────────────────────────────────
app.config['MYSQL_HOST']     = 'localhost'
app.config['MYSQL_USER']     = 'root'
app.config['MYSQL_PASSWORD'] = ''
app.config['MYSQL_DB']       = 'nscs_project'
app.config['MYSQL_CURSORCLASS'] = 'DictCursor'

mysql = MySQL(app)

# ─── LOGIN REQUIRED DECORATOR ─────────────────────────────────────────────────
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'loggedin' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

# ─── ROUTES ───────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'loggedin' in session:
        return redirect(url_for('welcome'))

    error = None
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        # Input validation
        if not username or not password:
            error = 'Please fill in all fields.'
        else:
            # ── SQL INJECTION PREVENTION: parameterised query ──────────────
            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute(
                'SELECT * FROM users WHERE username = %s', (username,)
            )
            account = cursor.fetchone()
            cursor.close()

            if account:
                # ── PASSWORD HASHING CHECK (bcrypt) ───────────────────────
                stored_hash = account['password']
                # Support both hashed and plain-text passwords for migration
                try:
                    password_ok = bcrypt.checkpw(
                        password.encode('utf-8'),
                        stored_hash.encode('utf-8') if isinstance(stored_hash, str) else stored_hash
                    )
                except Exception:
                    # Fallback for plain-text passwords (migration period)
                    password_ok = (password == stored_hash)

                if password_ok:
                    # ── SESSION MANAGEMENT ────────────────────────────────
                    session.permanent = True
                    session['loggedin']  = True
                    session['id']        = account['id']
                    session['username']  = account['username']
                    session['name']      = account.get('name', account['username'])
                    return redirect(url_for('welcome'))
                else:
                    error = 'Incorrect password.'
            else:
                error = 'Account not found.'

    return render_template('login.html', error=error)


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if 'loggedin' in session:
        return redirect(url_for('welcome'))

    error   = None
    success = None

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        name     = request.form.get('name', '').strip()
        password = request.form.get('password', '')
        confirm  = request.form.get('confirm_password', '')

        # ── VALIDATION ────────────────────────────────────────────────────
        if not all([username, name, password, confirm]):
            error = 'All fields are required.'
        elif not re.match(r'^[a-zA-Z0-9_]{3,20}$', username):
            error = 'Username must be 3-20 characters (letters, numbers, underscores).'
        elif len(password) < 8:
            error = 'Password must be at least 8 characters.'
        elif password != confirm:
            error = 'Passwords do not match.'
        else:
            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            # Check duplicate username — parameterised query
            cursor.execute('SELECT id FROM users WHERE username = %s', (username,))
            existing = cursor.fetchone()

            if existing:
                error = 'Username already taken.'
                cursor.close()
            else:
                # ── HASH PASSWORD ─────────────────────────────────────────
                hashed = bcrypt.hashpw(
                    password.encode('utf-8'), bcrypt.gensalt()
                ).decode('utf-8')

                cursor.execute(
                    'INSERT INTO users (username, name, password) VALUES (%s, %s, %s)',
                    (username, name, hashed)
                )
                mysql.connection.commit()
                cursor.close()
                success = 'Account created! You can now log in.'

    return render_template('signup.html', error=error, success=success)


@app.route('/welcome')
@login_required
def welcome():
    return render_template('welcome.html', name=session['name'], username=session['username'])


@app.route('/school')
@login_required
def school():
    return render_template('school.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


# ─── RUN ──────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
