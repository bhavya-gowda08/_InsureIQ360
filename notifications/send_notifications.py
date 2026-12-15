
import os
import smtplib
import requests
from email.message import EmailMessage
from dotenv import load_dotenv
from backend.databricks_reader import get_connection

load_dotenv(".env", override=True)


def send_email(subject, body):
    email = os.getenv("SMTP_EMAIL")
    password = os.getenv("SMTP_APP_PASSWORD")
    recipient = os.getenv("ALERT_RECIPIENT_EMAIL")

    if not all([email, password, recipient]):
        raise ValueError("Email configuration is incomplete in .env")

    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = email
    message["To"] = recipient
    message.set_content(body)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(email, password)
        server.send_message(message)


def send_slack(message):
    webhook = os.getenv("SLACK_WEBHOOK_URL")

    if not webhook:
        raise ValueError("Slack webhook is missing in .env")

    response = requests.post(
        webhook,
        json={"text": message},
        timeout=15
    )
    response.raise_for_status()


def deliver_notifications():
    connection = get_connection()
    cursor = connection.cursor()

    try:
        # TEST MODE: One Critical notification per channel.
        cursor.execute("""
            SELECT
                notification_id,
                claim_id,
                case_priority,
                notification_channel,
                recipient_role,
                trigger_reason
            FROM workspace.gold.gold_claim_notifications
            WHERE notification_status = 'PENDING'
              AND case_priority = 'CRITICAL'
            QUALIFY ROW_NUMBER() OVER (
                PARTITION BY notification_channel
                ORDER BY notification_id
            ) = 1
            ORDER BY notification_channel
        """)

        notifications = cursor.fetchall()

        print("Test notifications selected:", len(notifications))

        if not notifications:
            print("No pending Critical notifications found.")
            return

        sent = 0
        failed = 0

        for row in notifications:
            (
                notification_id,
                claim_id,
                priority,
                channel,
                role,
                reason
            ) = row

            subject = f"InsureIQ360 {priority} Claim Alert"

            body = (
                f"Claim ID: {claim_id}\n"
                f"Priority: {priority}\n"
                f"Recipient Role: {role}\n"
                f"Reason: {reason}\n"
            )

            try:
                if channel == "EMAIL":
                    send_email(subject, body)

                elif channel == "SLACK":
                    send_slack(
                        f"*{subject}*\n"
                        f"Claim ID: {claim_id}\n"
                        f"Priority: {priority}\n"
                        f"Recipient: {role}\n"
                        f"Reason: {reason}"
                    )

                else:
                    print(f"Skipped unsupported channel: {channel}")
                    continue

                cursor.execute("""
                    UPDATE workspace.gold.gold_claim_notifications
                    SET notification_status = 'SENT'
                    WHERE notification_id = ?
                      AND notification_status = 'PENDING'
                """, (notification_id,))

                sent += 1
                print(f"Sent: {notification_id}")

            except Exception as error:
                failed += 1
                print(f"Failed: {notification_id} - {error}")

        print("\nTest delivery completed.")
        print("Sent:", sent)
        print("Failed:", failed)

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    deliver_notifications()
