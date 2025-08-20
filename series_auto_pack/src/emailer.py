
from __future__ import annotations
import smtplib, ssl, mimetypes, os
from email.message import EmailMessage
from typing import List

def send_email(
    smtp_server: str,
    smtp_port: int,
    smtp_user: str,
    smtp_pass: str,
    to_emails: List[str],
    subject: str,
    body: str,
    attachments: list[str] = None,
):
    msg = EmailMessage()
    msg["From"] = smtp_user
    msg["To"] = ", ".join(to_emails)
    msg["Subject"] = subject
    msg.set_content(body)

    for path in attachments or []:
        ctype, encoding = mimetypes.guess_type(path)
        if ctype is None or encoding is not None:
            ctype = "application/octet-stream"
        maintype, subtype = ctype.split("/", 1)
        with open(path, "rb") as f:
            msg.add_attachment(f.read(), maintype=maintype, subtype=subtype, filename=os.path.basename(path))

    ctx = ssl.create_default_context()
    with smtplib.SMTP(smtp_server, smtp_port) as s:
        s.starttls(context=ctx)
        s.login(smtp_user, smtp_pass)
        s.send_message(msg)
