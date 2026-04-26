from fastapi_mail import FastMail, MessageSchema, ConnectionConfig, MessageType
from datetime import datetime
import os

# ── SMTP CONFIG ─────────────────────────────────
MAIL_USERNAME = os.getenv("MAIL_USERNAME")
MAIL_PASSWORD = os.getenv("MAIL_PASSWORD")

conf = ConnectionConfig(
    MAIL_USERNAME=MAIL_USERNAME,
    MAIL_PASSWORD=MAIL_PASSWORD,
    MAIL_FROM=MAIL_USERNAME,
    MAIL_FROM_NAME="CivicPulse",
    MAIL_PORT=587,
    MAIL_SERVER="smtp.gmail.com",
    MAIL_STARTTLS=True,
    MAIL_SSL_TLS=False,
    USE_CREDENTIALS=True,
    VALIDATE_CERTS=True
)


# ── EMAIL TEMPLATE ─────────────────────────────────────────
def _build_resolution_html(issue: dict) -> str:
    username = issue.get("username", "Citizen")
    description = issue.get("description", "N/A")
    dept = issue.get("department", "Relevant Department")
    location = issue.get("location", {}).get("label", "your area")
    upvotes = issue.get("upvotes", 0)
    urgency = issue.get("urgency", "Medium")

    # Format the Resolved Date nicely (e.g., "05 Mar 2026")
    raw_date = issue.get("updated_at")
    if isinstance(raw_date, datetime):
        resolved_date = raw_date.strftime("%d %b %Y")
    elif isinstance(raw_date, str):
        resolved_date = raw_date[:10] # Fallback if it's already a string
    else:
        resolved_date = "today"

    urgency_colors = {
        "Low": "#94a3b8",      # Slate 400
        "Medium": "#facc15",   # Yellow 400
        "High": "#fb923c",     # Orange 400
        "Critical": "#f87171"  # Red 400
    }
    urgency_color = urgency_colors.get(urgency, "#94a3b8")

    return f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
        <meta charset="UTF-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
        <title>Issue Resolved — CivicPulse</title>
        </head>
        <body style="margin:0;padding:0;background:#0f172a;font-family:'Segoe UI',Arial,sans-serif;color:#e2e8f0;">
        
        <!-- Wrapper -->
        <table width="100%" cellpadding="0" cellspacing="0" style="background:#0f172a;padding:40px 16px;">
            <tr><td align="center">
            <table width="600" cellpadding="0" cellspacing="0" style="max-width:600px;width:100%;">
        
                <!-- Header -->
                <tr>
                <td style="background:linear-gradient(135deg,#1e3a5f,#1e293b);border-radius:16px 16px 0 0;padding:36px 40px;text-align:center;">
                    <p style="margin:0 0 8px;font-size:13px;font-weight:700;letter-spacing:3px;text-transform:uppercase;color:#3b82f6;">CivicPulse</p>
                    <h1 style="margin:0;font-size:28px;font-weight:800;color:#ffffff;letter-spacing:-0.5px;">Issue Resolved ✓</h1>
                    <p style="margin:12px 0 0;font-size:15px;color:#94a3b8;">Good news, {username}! Your reported issue has been resolved.</p>
                </td>
                </tr>
        
                <!-- Body -->
                <tr>
                <td style="background:#1e293b;padding:36px 40px;">
        
                    <!-- Resolved badge -->
                    <div style="text-align:center;margin-bottom:28px;">
                    <span style="display:inline-block;background:#052e16;border:1px solid #166534;color:#4ade80;font-size:13px;font-weight:700;padding:8px 20px;border-radius:100px;letter-spacing:0.5px;">
                        ● RESOLVED on {resolved_date}
                    </span>
                    </div>
        
                    <!-- Issue description -->
                    <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:20px 24px;margin-bottom:24px;">
                    <p style="margin:0 0 6px;font-size:11px;font-weight:700;letter-spacing:2px;text-transform:uppercase;color:#475569;">Issue Description</p>
                    <p style="margin:0;font-size:15px;color:#cbd5e1;line-height:1.6;">{description}</p>
                    </div>
        
                    <!-- Meta grid -->
                    <table width="100%" cellpadding="0" cellspacing="0" style="margin-bottom:24px;">
                    <tr>
                        <td width="50%" style="padding:0 8px 12px 0;vertical-align:top;">
                        <div style="background:#0f172a;border:1px solid #334155;border-radius:10px;padding:14px 16px;">
                            <p style="margin:0 0 4px;font-size:10px;font-weight:700;letter-spacing:2px;text-transform:uppercase;color:#475569;">Department</p>
                            <p style="margin:0;font-size:14px;font-weight:600;color:#93c5fd;">{dept}</p>
                        </div>
                        </td>
                        <td width="50%" style="padding:0 0 12px 8px;vertical-align:top;">
                        <div style="background:#0f172a;border:1px solid #334155;border-radius:10px;padding:14px 16px;">
                            <p style="margin:0 0 4px;font-size:10px;font-weight:700;letter-spacing:2px;text-transform:uppercase;color:#475569;">Urgency</p>
                            <p style="margin:0;font-size:14px;font-weight:600;color:{urgency_color};">{urgency}</p>
                        </div>
                        </td>
                    </tr>
                    <tr>
                        <td width="50%" style="padding:0 8px 0 0;vertical-align:top;">
                        <div style="background:#0f172a;border:1px solid #334155;border-radius:10px;padding:14px 16px;">
                            <p style="margin:0 0 4px;font-size:10px;font-weight:700;letter-spacing:2px;text-transform:uppercase;color:#475569;">Location</p>
                            <p style="margin:0;font-size:14px;font-weight:600;color:#e2e8f0;">{location}</p>
                        </div>
                        </td>
                        <td width="50%" style="padding:0 0 0 8px;vertical-align:top;">
                        <div style="background:#0f172a;border:1px solid #334155;border-radius:10px;padding:14px 16px;">
                            <p style="margin:0 0 4px;font-size:10px;font-weight:700;letter-spacing:2px;text-transform:uppercase;color:#475569;">Community Upvotes</p>
                            <p style="margin:0;font-size:14px;font-weight:600;color:#a78bfa;">{upvotes} votes</p>
                        </div>
                        </td>
                    </tr>
                    </table>
        
                    <!-- Divider -->
                    <hr style="border:none;border-top:1px solid #334155;margin:28px 0;" />
        
                    <!-- Not satisfied message -->
                    <div style="background:#1a1f2e;border:1px solid #334155;border-left:3px solid #3b82f6;border-radius:0 10px 10px 0;padding:18px 20px;margin-bottom:28px;">
                    <p style="margin:0 0 6px;font-size:13px;font-weight:700;color:#93c5fd;">Not satisfied with the resolution?</p>
                    <p style="margin:0;font-size:14px;color:#94a3b8;line-height:1.6;">
                        If the issue persists or the resolution was inadequate, you can report it again on CivicPulse.
                        Your report will be treated as a new issue and routed to the relevant department.
                        Community upvotes help prioritise unresolved problems faster.
                    </p>
                    </div>
        
                    <!-- CTA -->
                    <div style="text-align:center;">
                    <a href="http://localhost:5173/citizen-feedpage"
                        style="display:inline-block;background:linear-gradient(135deg,#3b82f6,#6366f1);color:#ffffff;font-size:14px;font-weight:700;padding:14px 32px;border-radius:10px;text-decoration:none;letter-spacing:0.3px;">
                        View on CivicPulse →
                    </a>
                    </div>
        
                </td>
                </tr>
        
                <!-- Footer -->
                <tr>
                <td style="background:#0f172a;border-radius:0 0 16px 16px;padding:24px 40px;text-align:center;border-top:1px solid #1e293b;">
                    <p style="margin:0 0 4px;font-size:12px;color:#475569;">CivicPulse — Empowering citizens, improving cities.</p>
                    <p style="margin:0;font-size:11px;color:#334155;">You received this email because you reported an issue on CivicPulse.</p>
                </td>
                </tr>
        
            </table>
            </td></tr>
        </table>
        
        </body>
        </html>
    """


# ── SEND EMAIL FUNCTION ────────────────────────────────────
async def send_resolution_email(user_email: str, issue: dict) -> None:
    if not user_email:
        print("No user email found, skipping email.")
        return

    print("Sending resolution email to:", user_email)

    try:
        message = MessageSchema(
            subject="✅ Your reported issue has been resolved — CivicPulse",
            recipients=[user_email],
            body=_build_resolution_html(issue),
            subtype=MessageType.html,
        )
        fm = FastMail(conf)
        await fm.send_message(message)
        print("Email sent successfully")

    except Exception as e:
        print("Email sending failed")
        print(str(e))