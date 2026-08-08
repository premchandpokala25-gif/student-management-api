import os
import random
from flask_mail import Message
from app import mail


# =========================
# GENERATE OTP
# =========================

def generate_otp():
    """
    Generate a secure 6-digit OTP.
    """
    return str(random.randint(100000, 999999))


# =========================
# SEND OTP EMAIL
# =========================

def send_otp_email(receiver_email, otp):
    """
    Send OTP to the user's email address.

    Returns:
        True  -> Email sent successfully
        False -> Email sending failed
    """

    try:
        receiver_email = receiver_email.strip().lower()
        otp = str(otp).strip()

        if not receiver_email:
            print("ERROR: Receiver email is empty.")
            return False

        if not otp:
            print("ERROR: OTP is empty.")
            return False

        # Create email
        msg = Message(
            subject="Student Hub - Email Verification OTP",
            sender=mail.default_sender,
            recipients=[receiver_email]
        )

        msg.body = f"""
Hello,

Thank you for registering with Student Hub.

Your email verification OTP is:

{otp}

This OTP is valid for this registration session.

Please do not share this OTP with anyone.

If you did not request this OTP, you can safely ignore this email.

Regards,
Student Hub Team
"""

        # Send email
        mail.send(msg)

        print(f"OTP email successfully sent to: {receiver_email}")

        return True

    except Exception as e:
        print("EMAIL SENDING ERROR:", repr(e))
        return False
