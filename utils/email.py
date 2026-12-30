import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from flask import current_app


def send_password_reset_email(email, reset_url):
    mail_config = current_app.config
    sender = mail_config.get('MAIL_USERNAME', '').strip()
    password = mail_config.get('MAIL_PASSWORD', '')
    server_name = mail_config.get('MAIL_SERVER', '').strip()
    port = int(mail_config.get('MAIL_PORT', 587))

    if not sender or not password:
        raise RuntimeError('Mail credentials are not configured.')

    if not server_name:
        raise RuntimeError('Mail server is not configured.')

    message = MIMEMultipart()
    message['From'] = sender
    message['To'] = email
    message['Subject'] = 'Password Reset Link'
    message.attach(MIMEText(
        f'''Hello,

We received a request to reset your password. Use the link below to choose a new password:

{reset_url}

This link expires in 10 minutes and can only be used once.

If you did not request this password reset, you can ignore this email.

''',
        'plain',
    ))

    if port == 465:
        smtp_connection = smtplib.SMTP_SSL(server_name, port, timeout=15)
    else:
        smtp_connection = smtplib.SMTP(server_name, port, timeout=15)

    with smtp_connection as server:
        if port != 465:
            server.starttls()
        server.login(sender, password)
        server.send_message(message)