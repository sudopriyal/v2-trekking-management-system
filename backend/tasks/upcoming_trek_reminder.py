
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from flask_mail import Message

from celery_app import celery
from config import mail
from models import Users, Treks, Bookings


@celery.task(name="tasks.upcoming_trek_reminder.send_daily_reminders")
def send_daily_reminders():

    today = datetime.now(
        ZoneInfo("Asia/Kolkata")
    ).date()

    tomorrow = today + timedelta(days=1)

    # Find active trekkers with confirmed bookings
    # for treks starting tomorrow.
    reminders = Bookings.query.join(
        Users,
        Bookings.user_id == Users.id
    ).join(
        Treks,
        Bookings.trek_id == Treks.id
    ).filter(
        Bookings.status == "booked",
        Users.role == "trekker",
        Users.status == "active",
        Treks.start_date == tomorrow,
        Treks.status.in_(["open", "closed"])
    ).all()

    emails_sent = 0

    for booking in reminders:

        user = booking.user
        trek = booking.trek

        if not user.email:
            continue

        message = Message(
            subject=f"Reminder: Your trek {trek.name} is tomorrow!",
            recipients=[user.email],
            body=f"""
Hello {user.name},

Your upcoming trek is scheduled for tomorrow!

TREK DETAILS
------------------------------
Trek: {trek.name}
Location: {trek.location}
Difficulty: {trek.difficulty.title()}
Start Date: {trek.start_date}
End Date: {trek.end_date}
Duration: {trek.duration_days} days

PREPARATION INSTRUCTIONS
------------------------------
1. Arrive at the designated meeting point on time.
2. Carry a valid identity document.
3. Bring sufficient drinking water and snacks.
4. Wear comfortable trekking clothes and suitable footwear.
5. Carry weather-appropriate clothing and personal essentials.
6. Bring any personal medication you may need.
7. Follow the assigned trek staff's safety instructions.
8. Keep your emergency contact details accessible.

Please check your trek details before departure.

Have a safe and enjoyable trek!

Regards,
Trekking Management System
"""
        )

        mail.send(message)
        emails_sent += 1

    print(
        f"Daily trek reminders completed for {tomorrow}. "
        f"Emails sent: {emails_sent}"
    )

    return {
        "reminder_date": str(tomorrow),
        "emails_sent": emails_sent
    }
