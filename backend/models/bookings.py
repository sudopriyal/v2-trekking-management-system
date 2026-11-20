from datetime import datetime, timezone
from config import db


class Bookings(db.Model):
    __tablename__ = "bookings"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    trek_id = db.Column(
        db.Integer,
        db.ForeignKey("treks.id"),
        nullable=False
    )

    booking_date = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    status = db.Column(
        db.Enum(
            "booked",
            "cancelled",
            "completed",
            name="booking_status"
        ),
        default="booked",
        nullable=False
    )