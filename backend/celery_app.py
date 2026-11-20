from celery import Celery
from celery.schedules import crontab

from app import app


celery = Celery(
    "tms",
    broker=app.config["CELERY_BROKER_URL"],
    backend=app.config["CELERY_RESULT_BACKEND"]
)

celery.conf.update(
    timezone=app.config["CELERY_TIMEZONE"],
    enable_utc=True
)


class FlaskContextTask(celery.Task):

    abstract = True

    def __call__(self, *args, **kwargs):
        with app.app_context():
            return self.run(*args, **kwargs)


celery.Task = FlaskContextTask


# Monthly report schedule
celery.conf.beat_schedule = {

    "generate-monthly-activity-report": {
        "task": "tasks.monthly_report.generate_monthly_report",
        "schedule": crontab(
            day_of_month=1,
            hour=9,
            minute=0
        )
    },

    "send-daily-trek-reminders": {
        "task": "tasks.upcoming_trek_reminder.send_daily_reminders",
        "schedule": crontab(
            hour=9,
            minute=0
        )
    }
}

# Register task
import tasks.monthly_report
import tasks.trek_history_export
import tasks.upcoming_trek_reminder