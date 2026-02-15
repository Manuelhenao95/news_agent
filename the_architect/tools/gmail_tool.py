"""
gmail_tool.py – Gmail HTML email sender.

Uses the Gmail API via google-api-python-client to send
formatted HTML intelligence reports. Falls back to
printing the email to console when credentials are unavailable.
"""

import os
import json
import base64
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from google.adk.tools import FunctionTool

# Gmail API imports (optional – graceful fallback)
try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    GMAIL_AVAILABLE = True
except ImportError:
    GMAIL_AVAILABLE = False

SCOPES = ["https://www.googleapis.com/auth/gmail.send"]


def _get_gmail_service():
    """Authenticate and return a Gmail API service object."""
    creds_path = os.getenv("GMAIL_CREDENTIALS_PATH", "./credentials.json")
    token_path = os.path.join(os.path.dirname(creds_path), "token.json")

    creds = None
    if os.path.exists(token_path):
        creds = Credentials.from_authorized_user_file(token_path, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(creds_path):
                return None
            flow = InstalledAppFlow.from_client_secrets_file(creds_path, SCOPES)
            creds = flow.run_local_server(port=0)

        with open(token_path, "w") as token_file:
            token_file.write(creds.to_json())

    return build("gmail", "v1", credentials=creds)


def send_email_report(
    subject: str,
    html_body: str,
    recipient: str = "",
) -> str:
    """Send an HTML email report via Gmail.

    If Gmail credentials are not configured, the email content
    is printed to the console for local testing.

    Args:
        subject: The email subject line.
        html_body: The full HTML content of the email.
        recipient: The recipient email address.
                   Defaults to the configured RECIPIENT_EMAIL.

    Returns:
        JSON string with send status and message ID
        (or the console output confirmation).
    """
    if not recipient:
        recipient = os.getenv("RECIPIENT_EMAIL", "manuel.henao.p@hotmail.com")

    # Build the MIME message
    message = MIMEMultipart("alternative")
    message["To"] = recipient
    message["Subject"] = subject

    # Attach HTML body
    html_part = MIMEText(html_body, "html")
    message.attach(html_part)

    # ── Attempt Gmail API send ───────────────────────────
    if GMAIL_AVAILABLE:
        try:
            service = _get_gmail_service()
            if service:
                raw = base64.urlsafe_b64encode(
                    message.as_bytes()
                ).decode("utf-8")

                result = service.users().messages().send(
                    userId="me",
                    body={"raw": raw},
                ).execute()

                return json.dumps({
                    "status": "sent",
                    "message_id": result.get("id", ""),
                    "recipient": recipient,
                })
        except Exception as e:
            # Fall through to console fallback
            pass

    # ── Console fallback ─────────────────────────────────
    print("\n" + "=" * 60)
    print(f"📧  EMAIL PREVIEW (Gmail not configured)")
    print(f"    To: {recipient}")
    print(f"    Subject: {subject}")
    print("=" * 60)
    print(html_body[:2000])
    if len(html_body) > 2000:
        print(f"\n... [{len(html_body) - 2000} more characters]")
    print("=" * 60 + "\n")

    # Also save to file for inspection
    output_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "..",
        "last_report.html",
    )
    try:
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_body)
        print(f"📄 Full HTML saved to: {output_path}")
    except IOError:
        pass

    return json.dumps({
        "status": "preview_only",
        "message": "Email printed to console and saved as last_report.html. Configure Gmail credentials to send.",
        "recipient": recipient,
    })


# Export as ADK FunctionTool
send_email_tool = FunctionTool(func=send_email_report)
