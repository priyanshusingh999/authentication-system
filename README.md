# Authentication System

A Flask authentication application with account registration, sign-in, a protected
dashboard, and an email-based password reset flow. User accounts and reset
verification data are stored in MongoDB.

## Features

- Register with a name, username, email address, and password.
- Sign in with a username and password.
- Protect the dashboard behind a login session.
- Reset a password using a one-time email link.
- Hash account passwords and reset tokens before storing them.
- Enforce a minimum password length of 8 characters.
- Expire reset links after 10 minutes.

## Screenshots

### Create an account

Register with your name, username, email address, and password.

![Create account screen](screenshots/signup.png)

### Sign in

Sign in with an existing username and password.

![Login screen](screenshots/login.png)

### Request a password reset

Submit the email address associated with the account to request a reset link.

![Forgot password screen](screenshots/forgot-password.png)

### Reset the password

Open the one-time link delivered to the account's email address, then enter and
confirm the new password.

![Reset password screen](screenshots/reset-password.png)

## Requirements

- Python 3
- MongoDB (local or hosted)
- An SMTP account for sending password-reset emails

## Run locally

From the `auth_info` directory, create and activate a virtual environment, then
install the dependencies:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Configure the application in PowerShell before starting it:

```powershell
$env:SECRET_KEY = "set-a-long-random-secret"
$env:MONGO_URI = "mongodb://localhost:27017"
$env:MONGO_DBNAME = "smart-authentication"
$env:MAIL_SERVER = "smtp.example.com"
$env:MAIL_PORT = "465"
$env:MAIL_USERNAME = "your-smtp-account"
$env:MAIL_PASSWORD = "your-smtp-password"
$env:PUBLIC_BASE_URL = "http://localhost:5000"
```

Use SMTP port `465` for implicit SSL or another SMTP port that supports STARTTLS.
The application starts MongoDB collections and indexes as needed.

Start the development server:

```powershell
python app.py
```

Open the local address printed by Flask in your browser. The `/` page redirects
to the sign-in page; a successful sign-in opens the protected dashboard.

## Password reset flow

1. Open **Forgot Password?** from the sign-in page and submit the registered email.
2. Open the reset link sent to that email address.
3. Set and confirm a new password.
4. Sign in with the updated password.

The link contains a random token valid for 10 minutes. Only its hash is stored,
and submitting a valid link consumes it so it cannot be reused.

## Configuration reference

| Environment variable | Purpose |
| --- | --- |
| `SECRET_KEY` | Flask session signing key. Keep it private and stable between app restarts. |
| `MONGO_URI` | MongoDB connection string. |
| `MONGO_DBNAME` | MongoDB database name. |
| `MAIL_SERVER` | SMTP server hostname. |
| `MAIL_PORT` | SMTP port. Port `465` uses SSL; other configured ports use STARTTLS. |
| `MAIL_USERNAME` | SMTP account used to send password reset emails. |
| `MAIL_PASSWORD` | SMTP account password or app-specific password. |
| `PUBLIC_BASE_URL` | Public application origin used to build reset links (for example, `https://example.com`). |

Set these values in the environment rather than committing credentials. The
current `config.py` includes built-in connection and mail defaults; replace
those with private environment configuration before sharing or deploying the
application, and rotate any credentials that may have been exposed.

## Project layout

```text
auth_info/
|-- app.py                    # Flask application and dashboard
|-- config.py                 # Application configuration
|-- requirements.txt          # Python dependencies
|-- routes/
|   `-- authentication.py     # Registration, login, and password reset routes
|-- utils/
|   |-- database.py           # MongoDB collections and user helpers
|   `-- email.py              # Password reset link email delivery
|-- templates/
|   |-- auth/                  # Authentication pages
|   |-- base.html
|   `-- dashboard.html
|-- static/                    # CSS and JavaScript assets
└-- screenshots/               # README screenshots
```