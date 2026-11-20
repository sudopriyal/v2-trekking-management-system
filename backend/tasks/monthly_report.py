
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from flask import render_template
from flask_mail import Message
from sqlalchemy import func

from celery_app import celery
from config import db, mail
from app import app
from models import Users, Treks, Bookings


def get_report_dates(year=None, month=None):

    # Allow manual month/year for testing
    if year is not None and month is not None:

        start_date = date(year, month, 1)

    else:

        today = datetime.now(
            ZoneInfo("Asia/Kolkata")
        ).date()

        # First day of current month
        first_day = today.replace(day=1)

        # Last day of previous month
        previous_month_last_day = first_day - timedelta(days=1)

        start_date = previous_month_last_day.replace(day=1)

    # First day of the following month
    if start_date.month == 12:
        next_month = date(start_date.year + 1, 1, 1)
    else:
        next_month = date(start_date.year, start_date.month + 1, 1)

    return start_date, next_month


@celery.task(name="tasks.monthly_report.generate_monthly_report")
def generate_monthly_report(year=None, month=None):

    start_date, next_month = get_report_dates(year, month)

    # Only completed treks conducted during the report month
    completed_treks = Treks.query.filter(
        Treks.status == "completed",
        Treks.end_date >= start_date,
        Treks.end_date < next_month
    ).all()

    trek_ids = [trek.id for trek in completed_treks]

    # Total distinct users who participated
    if trek_ids:

        total_users = db.session.query(
            func.count(func.distinct(Bookings.user_id))
        ).filter(
            Bookings.trek_id.in_(trek_ids),
            Bookings.status == "completed"
        ).scalar() or 0

        # Most popular treks based on distinct participants
        popular_treks = db.session.query(
            Treks.name,
            func.count(
                func.distinct(Bookings.user_id)
            ).label("participants")
        ).join(
            Bookings,
            Bookings.trek_id == Treks.id
        ).filter(
            Treks.id.in_(trek_ids),
            Bookings.status == "completed"
        ).group_by(
            Treks.id,
            Treks.name
        ).order_by(
            func.count(
                func.distinct(Bookings.user_id)
            ).desc()
        ).limit(5).all()

    else:
        total_users = 0
        popular_treks = []

    total_treks = len(completed_treks)

    # Find admin email addresses
    admins = Users.query.filter_by(role="admin").all()

    admin_emails = [
        admin.email
        for admin in admins
        if admin.email
    ]

    if not admin_emails:
        print("No admin email address found.")
        return

    # Generate HTML email
    html_content = render_template(
        "emails/monthly_report.html",
        report_month=start_date.strftime("%B %Y"),
        total_treks=total_treks,
        total_users=total_users,
        popular_treks=popular_treks
    )

    # Send email
    message = Message(
        subject=f"TMS Monthly Activity Report - {start_date.strftime('%B %Y')}",
        recipients=admin_emails,
        html=html_content
    )

    mail.send(message)

    print(
        f"Monthly report sent for {start_date.strftime('%B %Y')}"
    )

    return {
        "month": start_date.strftime("%B %Y"),
        "total_treks": total_treks,
        "total_users": total_users,
        "popular_treks": len(popular_treks),
        "email_sent": True
    }
