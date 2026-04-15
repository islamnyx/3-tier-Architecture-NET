# NSCS Cybersecurity Portal — Setup Guide
**National School of Cybersecurity · Flask + MySQL Project**

**Team:** Bendif Islam · Fellag Abdelrahmen · Toubi Nizar · Bourouba Younes · Skender Ishak

---

## What You Will Receive

```
NSCS_Project/
├── app.py                   ← Main Flask application
├── templates/
│   ├── login.html           ← Login page
│   ├── signup.html          ← Registration page
│   ├── welcome.html         ← Secure dashboard
│   └── school.html          ← NSCS school introduction page
├── NSCS_Project_Report.html ← Full project report (open in browser)
└── README.md                ← This file
```

---

## Requirements

| Software | Version | Download |
|----------|---------|----------|
| XAMPP | Any recent | https://www.apachefriends.org |
| Python | 3.10+ | https://www.python.org/downloads |

---

## Step 1 — Install Python Packages

Open **Command Prompt** and run:

```bash
pip install flask flask-mysqldb bcrypt
```

If `pip` is not recognized, try:

```bash
python -m pip install flask flask-mysqldb bcrypt
```

---

## Step 2 — Start XAMPP

1. Open **XAMPP Control Panel**
2. Click **Start** next to **Apache**
3. Click **Start** next to **MySQL**
4. Both should show green — if not, see the Troubleshooting section below

---

## Step 3 — Create the Database

1. Open your browser and go to: **http://localhost/phpmyadmin**
2. Click **New** in the left sidebar
3. Name the database: `nscs_project` → click **Create**
4. Click on `nscs_project` in the left sidebar
5. Click the **SQL** tab at the top
6. Paste the following and click **Go**:

```sql
CREATE TABLE users (
  id         INT          AUTO_INCREMENT PRIMARY KEY,
  username   VARCHAR(20)  UNIQUE NOT NULL,
  name       VARCHAR(100) NOT NULL,
  password   VARCHAR(255) NOT NULL,
  created_at TIMESTAMP    DEFAULT CURRENT_TIMESTAMP
);
```

> **Note:** There are no hardcoded test users. The application uses a real signup system — accounts are created through the registration page.

---

## Step 4 — Place the Project Files

Copy the project folder to:

```
C:\xampp\htdocs\flask_nscs\
```

The final structure must look exactly like this:

```
C:\xampp\htdocs\flask_nscs\
├── app.py
└── templates\
    ├── login.html
    ├── signup.html
    ├── welcome.html
    └── school.html
```

> **Important:** The folder must be named `flask_nscs` and `templates` must be a subfolder inside it.

---

## Step 5 — Run the Application

1. Open **Command Prompt**
2. Navigate to the project folder:

```bash
cd C:\xampp\htdocs\flask_nscs
```

3. Start the Flask server:

```bash
python app.py
```

If that does not work, try:

```bash
py -3 app.py
```

4. You should see:

```
* Running on http://127.0.0.1:5000
* Running on http://0.0.0.0:5000
* Debugger is active!
```

5. **Keep this Command Prompt window open** — closing it stops the server.

---

## Step 6 — Test the Application

Open your browser and go to: **http://localhost:5000**

**Normal flow:**
1. You land on the **Login** page
2. Click **REGISTER** to create a new account
3. Fill in your name, username, and password (min 8 characters)
4. You are redirected back to Login with a success message
5. Log in with your new credentials
6. You arrive at the **secure dashboard**
7. Click the big **NSCS** button to visit the school introduction page
8. Click **LOGOUT** — you are sent back to Login
9. Try visiting `http://localhost:5000/welcome` directly — it redirects to Login (session protection working)

---

## Security Features Implemented

| Feature | How It Works |
|---------|-------------|
| **Password Hashing** | Bcrypt with automatic salt — passwords are never stored in plain text |
| **SQL Injection Prevention** | All queries use parameterised statements via MySQLdb cursor |
| **Session Management** | Server-side session with 30-minute timeout and `@login_required` route decorator |
| **Input Validation** | Regex-enforced username format and minimum password length, validated server-side |

---

## Troubleshooting

### `ModuleNotFoundError: No module named 'flask'`
Flask is installed for a different Python version than the one running the script.

**Fix:**
```bash
python -m pip install flask flask-mysqldb bcrypt
```
Then run with:
```bash
python app.py
```
If that still fails, find which Python has Flask installed:
```bash
pip show flask
```
Note the `Location` path — use that Python executable to run the app.

---

### `ModuleNotFoundError: No module named 'MySQLdb'`
The MySQL connector is missing.

**Fix:**
```bash
pip install mysqlclient
```
On some systems:
```bash
pip install PyMySQL
```

---

### `Can't connect to MySQL server` or `OperationalError`
The database is not running or the credentials are wrong.

**Fix:**
1. Open XAMPP Control Panel — make sure MySQL shows **green / Running**
2. Open `app.py` and verify lines 14–17:
```python
app.config['MYSQL_HOST']     = 'localhost'
app.config['MYSQL_USER']     = 'root'
app.config['MYSQL_PASSWORD'] = ''          # leave empty for default XAMPP
app.config['MYSQL_DB']       = 'nscs_project'
```
3. Open phpMyAdmin (`http://localhost/phpmyadmin`) and confirm the `nscs_project` database exists with a `users` table.

---

### `TemplateNotFound: login.html`
Flask cannot find the HTML files.

**Fix:** Verify the folder structure is exactly:
```
flask_nscs\
    app.py
    templates\
        login.html
        signup.html
        welcome.html
        school.html
```
The `templates` folder must be directly inside `flask_nscs`, at the same level as `app.py`.

---

### `Address already in use` — Port 5000 is busy
Another program is using port 5000.

**Fix:** Open `app.py`, find the last line, and change the port:
```python
app.run(debug=True, host='0.0.0.0', port=5001)
```
Then visit `http://localhost:5001` instead.

---

### Login always fails even with correct credentials
If you created the database from an older version of this project that stored plain-text passwords, hashes will not match.

**Fix:** Open phpMyAdmin → select `nscs_project` → `users` table → delete all rows. Then register a fresh account through the signup page.

---

### Page shows but has no styling / broken layout
The fonts load from Google Fonts — an internet connection is required for the full visual effect.

**Fix:** Ensure the machine running the demo has internet access. The application itself works offline; only the fonts will fall back to a system monospace font.

---

## How to Stop the Server

In the Command Prompt where Flask is running, press:

```
Ctrl + C
```

You will see `KeyboardInterrupt`. To restart: `python app.py`

---

## Project Report

The file `NSCS_Project_Report.html` is a standalone report — open it directly in any web browser. No server or installation required.

---

*NSCS · National School of Cybersecurity · Algeria · 2026*
