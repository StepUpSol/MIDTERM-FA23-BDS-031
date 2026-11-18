"""Send a single build result using a Jenkins-bound Gmail app password."""
import os
import smtplib
import ssl
from email.message import EmailMessage

sender = 'umarshafqat502@gmail.com'
message = EmailMessage()
message['From'] = sender
message['To'] = 'qasimalik@gmail.com'
message['Subject'] = f"FA23-BDS-031 | {os.environ['BUILD_RESULT']} | Build {os.environ['BUILD_NUMBER']}"
message.set_content(f"CSC418 retraining result: {os.environ['BUILD_RESULT']}\n"
                    f"Git commit: {os.getenv('GIT_COMMIT', 'checkout unavailable')}\n")
with smtplib.SMTP_SSL('smtp.gmail.com', 465, context=ssl.create_default_context(), timeout=15) as smtp:
    smtp.login(sender, os.environ['GMAIL_APP_PASSWORD'])
    smtp.send_message(message)
