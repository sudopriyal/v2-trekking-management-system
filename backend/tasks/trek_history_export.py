
import csv
from io import StringIO

from flask_mail import Message

from celery_app import celery
from config import db, mail
from models import Users, Treks, Bookings


@celery.task(name="tasks.trek_history_export.send_trek_history_csv")
def send_trek_history_csv(user_id):

    user = Users.query.get(user_id)

    if not user or not user.email:
        print("User or user email not found.")
        return {
            "email_sent": False,
            "message": "User email not found."
        }

    # Get this user's completed trek bookings
    bookings = Bookings.query.join(
        Treks,
        Bookings.trek_id == Treks.id
    ).filter(
        Bookings.user_id == user_id,
        Bookings.status == "completed"
    ).order_by(
        Treks.end_date.desc()
    ).all()

    # Generate CSV in memory
    csv_file = StringIO()
    writer = csv.writer(csv_file)

    writer.writerow([
        "Trek Name",
        "Location",
        "Difficulty",
        "Duration (Days)",
        "Start Date",
        "End Date",
        "Booking Date"
    ])

    for booking in bookings:

        trek = booking.trek

        writer.writerow([
            trek.name,
            trek.location,
            trek.difficulty,
            trek.duration_days,
            trek.start_date,
            trek.end_date,
            booking.booking_date
        ])

    csv_content = csv_file.getvalue().encode("utf-8-sig")

    # Create email
    message = Message(
        subject="Your Trekking History CSV Export",
        recipients=[user.email],
        body=(
            f"Hello {user.name},\n\n"
            "Your trekking history CSV export is ready. "
            "Please find the attached file.\n\n"
            "Regards,\nTrekking Management System"
        )
    )

    message.attach(
        "trek_history.csv",
        "text/csv",
        csv_content
    )

    mail.send(message)

    print(f"Trek history CSV sent to {user.email}")

    return {
        "user_id": user_id,
        "records_exported": len(bookings),
        "email_sent": True
    }
