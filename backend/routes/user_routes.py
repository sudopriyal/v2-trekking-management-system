from flask import Blueprint, jsonify, request, session
from config import db, cache
from utils.cache_utils import invalidate_cache
from models import Bookings, Treks, Users
from utils.helper import user_to_dict, trek_to_dict, booking_to_dict
from utils.decorators import trekker_required, only_trekker_required
from sqlalchemy import func

user_bp = Blueprint("user", __name__, url_prefix='/api/user')

def available_treks_cache_key():
    user_id = session.get("user_id")
    filters = sorted(request.args.items())

    return f"available_treks:{user_id}:{filters}"

@user_bp.route('/profile/<int:user_id>', methods=['GET'])
@trekker_required('user_id')
def get_user_profile(user_id):

    try:
        user = Users.query.get(user_id)

        if not user:
            return jsonify({
                'error': 'User not found.'
            }), 404

        if user.status != 'active':
            return jsonify({
                'error': 'This account is not active.'
            }), 403

        bookings = Bookings.query.filter_by(
            user_id=user_id
        ).all()

        total_bookings = len(bookings)

        completed_treks = sum(
            1 for booking in bookings
            if booking.status == 'completed'
        )

        user_data = user_to_dict(user)

        user_data.update({
            'total_bookings': total_bookings,
            'completed_treks': completed_treks
        })

        return jsonify({
            'user': user_data
        }), 200

    except Exception as e:
        print('User Profile Error:', str(e))

        return jsonify({
            'error': 'Failed to load user profile.'
        }), 500



@user_bp.route("/profile/<int:user_id>", methods=["PUT"])
@trekker_required("user_id")
def edit_user_profile(user_id):

    try:
        user = Users.query.get_or_404(user_id)

        if user.status != "active":
            return jsonify({
                "error": "This account is not active."
            }), 403

        data = request.get_json(silent=True) or {}

        name = data.get("name", "").strip()
        email = data.get("email", "").strip().lower()
        phone = data.get("phone", "").strip()

        if not name or not email or not phone:
            return jsonify({
                "error": "All fields are required."
            }), 400

        # Check for duplicate email
        existing_user = Users.query.filter(
            Users.email == email,
            Users.id != user.id
        ).first()

        if existing_user:
            return jsonify({
                "error": "Email address is already registered."
            }), 400

        user.name = name
        user.email = email
        user.phone = phone

        db.session.commit()
        invalidate_cache()

        return jsonify({
            "message": "Profile updated successfully.",
            "user": {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "phone": user.phone
            }
        }), 200

    except Exception as e:
        db.session.rollback()
        print("Edit User Profile Error:", str(e))

        return jsonify({
            "error": "Failed to update user profile."
        }), 500



@user_bp.route("/available-treks", methods=["GET"])
@only_trekker_required
@cache.cached(timeout=120, key_prefix=available_treks_cache_key)
def available_treks():

    from datetime import date

    user_id = session["user_id"]

    try:
        Users.query.get_or_404(user_id)

        # Treks already booked by the current user
        booked_trek_ids = db.session.query(
            Bookings.trek_id
        ).filter(
            Bookings.user_id == user_id,
            Bookings.status == "booked"
        )

        # Only upcoming open treks not already booked
        query = Treks.query.filter(
            Treks.status == "open",
            Treks.start_date >= date.today(),
            ~Treks.id.in_(booked_trek_ids)
        )

        # Filters
        duration = request.args.get("duration", "").strip()
        difficulty = request.args.get("difficulty", "").strip()
        location = request.args.get("location", "").strip()

        if duration:
            try:
                duration = int(duration)

                if duration <= 0:
                    raise ValueError

                query = query.filter(
                    Treks.duration_days == duration
                )

            except ValueError:
                return jsonify({
                    "error": "Invalid duration."
                }), 400

        if difficulty:
            query = query.filter(
                Treks.difficulty == difficulty
            )

        if location:
            query = query.filter(
                Treks.location.ilike(f"%{location}%")
            )

        # Sort by nearest upcoming trek
        open_treks = query.order_by(
            Treks.start_date.asc()
        ).all()

        trek_data = []

        for trek in open_treks:

            occupied_slots = db.session.query(
                func.count(Bookings.id)
            ).filter(
                Bookings.trek_id == trek.id,
                Bookings.status == "booked"
            ).scalar() or 0

            trek_info = trek_to_dict(trek)

            trek_info["occupied_slots"] = occupied_slots
            trek_info["remaining_slots"] = max(
                trek.total_slots - occupied_slots, 0
            )

            trek_data.append(trek_info)

        # Locations for the filter dropdown
        locations = [
            row[0]
            for row in db.session.query(Treks.location)
            .filter(
                Treks.status == "open",
                Treks.start_date >= date.today()
            )
            .distinct()
            .order_by(Treks.location)
            .all()
        ]

        return jsonify({
            "treks": trek_data,
            "locations": locations
        }), 200

    except Exception as e:
        print("Available Treks Error:", str(e))

        return jsonify({
            "error": "Failed to fetch available treks."
        }), 500



@user_bp.route("/trek-history/<int:user_id>", methods=["GET"])
@trekker_required("user_id")
def trek_history(user_id):

    try:
        completed_bookings = (
            Bookings.query
            .filter_by(
                user_id=user_id,
                status="completed"
            )
            .join(Treks)
            .order_by(Treks.end_date.desc())
            .all()
        )

        completed_treks_count = len(completed_bookings)

        total_trek_days = sum(
            booking.trek.duration_days
            for booking in completed_bookings
        )

        latest_trek = (
            trek_to_dict(completed_bookings[0].trek)
            if completed_bookings else None
        )

        history = []

        for booking in completed_bookings:
            booking_data = booking_to_dict(booking)
            booking_data["trek"] = trek_to_dict(booking.trek)
            history.append(booking_data)

        return jsonify({
            "history": history,
            "completed_treks_count": completed_treks_count,
            "total_trek_days": total_trek_days,
            "latest_trek": latest_trek
        }), 200

    except Exception as e:
        print("Trek History Error:", str(e))
        return jsonify({
            "error": "Failed to fetch trek history."
        }), 500

@user_bp.route("/my-bookings/<int:user_id>", methods=["GET"])
@trekker_required("user_id")
def my_bookings(user_id):

    try:
        bookings = (
            Bookings.query
            .filter_by(user_id=user_id, status="booked")
            .join(Treks)
            .filter(Treks.status != "completed")
            .order_by(Treks.start_date.asc())
            .all()
        )

        booking_data = []

        for booking in bookings:

            trek = booking.trek

            occupied_slots = Bookings.query.filter_by(
                trek_id=trek.id,
                status="booked"
            ).count()

            trek_info = trek_to_dict(trek)
            trek_info["occupied_slots"] = occupied_slots
            trek_info["remaining_slots"] = max(
                trek.total_slots - occupied_slots, 0
            )

            data = booking_to_dict(booking)
            data["trek"] = trek_info

            booking_data.append(data)

        return jsonify({
            "bookings": booking_data
        }), 200

    except Exception as e:
        print("My Bookings Error:", str(e))
        return jsonify({
            "error": "Failed to fetch bookings."
        }), 500


@user_bp.route("/book-trek/<int:trek_id>", methods=["POST"])
@only_trekker_required
def book_trek(trek_id):

    try:
        user_id = session["user_id"]

        trek = Treks.query.get_or_404(trek_id)

        # 1. Trek must be open
        if trek.status != "open":
            return jsonify({
                "error": "Bookings are closed for this trek."
            }), 400

        # 2. Trek must not have started
        from datetime import date

        if trek.start_date < date.today():
            return jsonify({
                "error": "This trek has already started."
            }), 400

        # 3. Prevent duplicate active bookings
        existing_booking = Bookings.query.filter_by(
            user_id=user_id,
            trek_id=trek_id,
            status="booked"
        ).first()

        if existing_booking:
            return jsonify({
                "error": "You have already booked this trek."
            }), 400

        # 4. Check available slots
        occupied_slots = Bookings.query.filter_by(
            trek_id=trek_id,
            status="booked"
        ).count()

        remaining_slots = trek.total_slots - occupied_slots

        if remaining_slots <= 0:
            return jsonify({
                "error": "This trek is fully booked."
            }), 400

        # 5. Create booking
        booking = Bookings(
            user_id=user_id,
            trek_id=trek_id,
            status="booked"
        )

        db.session.add(booking)
        db.session.commit()

        invalidate_cache()

        return jsonify({
            "message": "Trek booked successfully.",
            "booking": booking_to_dict(booking)
        }), 201

    except Exception as e:
        db.session.rollback()
        print("Book Trek Error:", str(e))
        return jsonify({
            "error": "Failed to book trek."
        }), 500


@user_bp.route("/cancel-booking/<int:booking_id>", methods=["POST"])
@only_trekker_required
def cancel_booking(booking_id):

    try:
        user_id = session["user_id"]

        booking = Bookings.query.filter_by(
            id=booking_id,
            user_id=user_id,
            status="booked"
        ).first()

        if not booking:
            return jsonify({
                "error": "Active booking not found."
            }), 404

        trek = booking.trek

        if trek.status != "open":
            return jsonify({
                "error": "Bookings can only be cancelled while registrations are open."
            }), 400

        booking.status = "cancelled"

        db.session.commit()
        invalidate_cache()

        return jsonify({
            "message": "Booking cancelled successfully."
        }), 200

    except Exception as e:
        db.session.rollback()
        print("Cancel Booking Error:", str(e))
        return jsonify({
            "error": "Failed to cancel booking."
        }), 500

@user_bp.route("/view-trek/<int:trek_id>", methods=["GET"])
@only_trekker_required
def view_trek(trek_id):

    try:
        user_id = session["user_id"]

        trek = Treks.query.get_or_404(trek_id)

        occupied_slots = Bookings.query.filter_by(
            trek_id=trek.id,
            status="booked"
        ).count()

        remaining_slots = max(
            trek.total_slots - occupied_slots, 0
        )

        my_booking = Bookings.query.filter_by(
            user_id=user_id,
            trek_id=trek.id,
            status="booked"
        ).first()

        trek_data = trek_to_dict(trek)

        trek_data.update({
            "occupied_slots": occupied_slots,
            "remaining_slots": remaining_slots,
            "is_booked": my_booking is not None,
            "booking_id": my_booking.id if my_booking else None
        })

        return jsonify({
            "trek": trek_data
        }), 200

    except Exception as e:
        print("View Trek Error:", str(e))
        return jsonify({
            "error": "Failed to fetch trek details."
        }), 500


@user_bp.route("/dashboard", methods=["GET"])
@only_trekker_required
@cache.cached(timeout=120, key_prefix=lambda: f"trekker_dashboard:{session.get('user_id')}")
def trekker_dashboard():

    from datetime import date

    user_id = session["user_id"]

    try:
        user = Users.query.get_or_404(user_id)

        # Treks already booked by the user
        booked_trek_ids = db.session.query(
            Bookings.trek_id
        ).filter(
            Bookings.user_id == user_id,
            Bookings.status == "booked"
        )

        # Active bookings (open and closed treks)
        active_bookings_count = (
            db.session.query(func.count(Bookings.id))
            .join(Treks)
            .filter(
                Bookings.user_id == user_id,
                Bookings.status == "booked",
                Treks.status.in_(["open", "closed"])
            )
            .scalar() or 0
        )

        # Available upcoming treks
        available_treks_count = Treks.query.filter(
            Treks.status == "open",
            Treks.start_date >= date.today(),
            ~Treks.id.in_(booked_trek_ids)
        ).count()

        # Completed treks
        completed_treks_count = Bookings.query.filter_by(
            user_id=user_id,
            status="completed"
        ).count()

        # Total days spent trekking
        total_trek_days = (
            db.session.query(
                func.coalesce(func.sum(Treks.duration_days), 0)
            )
            .join(Bookings, Bookings.trek_id == Treks.id)
            .filter(
                Bookings.user_id == user_id,
                Bookings.status == "completed"
            )
            .scalar()
        )

        # Upcoming open treks not already booked
        upcoming_treks = Treks.query.filter(
            Treks.status == "open",
            Treks.start_date >= date.today(),
            ~Treks.id.in_(booked_trek_ids)
        ).order_by(
            Treks.start_date.asc()
        ).all()

        upcoming_trek_data = []

        for trek in upcoming_treks:

            occupied_slots = Bookings.query.filter_by(
                trek_id=trek.id,
                status="booked"
            ).count()

            trek_info = trek_to_dict(trek)

            trek_info["occupied_slots"] = occupied_slots
            trek_info["remaining_slots"] = max(
                trek.total_slots - occupied_slots, 0
            )

            upcoming_trek_data.append(trek_info)

        # Current user's active bookings
        bookings = (
            Bookings.query
            .filter_by(
                user_id=user_id,
                status="booked"
            )
            .join(Treks)
            .filter(
                Treks.status.in_(["open", "closed"])
            )
            .order_by(Treks.start_date.asc())
            .all()
        )

        booked_trek_data = []

        for booking in bookings:

            trek = booking.trek

            occupied_slots = Bookings.query.filter_by(
                trek_id=trek.id,
                status="booked"
            ).count()

            trek_info = trek_to_dict(trek)

            trek_info["occupied_slots"] = occupied_slots
            trek_info["remaining_slots"] = max(
                trek.total_slots - occupied_slots, 0
            )

            booking_info = booking_to_dict(booking)
            booking_info["trek"] = trek_info

            booked_trek_data.append(booking_info)

        return jsonify({
            "user": {
                "name": user.name
            },
            "summary": {
                "active_bookings_count": active_bookings_count,
                "available_treks_count": available_treks_count,
                "completed_treks_count": completed_treks_count,
                "total_trek_days": total_trek_days
            },
            "upcoming_treks": upcoming_trek_data,
            "booked_treks": booked_trek_data
        }), 200

    except Exception as e:
        print("Trekker Dashboard Error:", str(e))

        return jsonify({
            "error": "Failed to fetch trekker dashboard."
        }), 500

@user_bp.route("/export-trek-history", methods=["POST"])
@only_trekker_required
def export_trek_history():

    from tasks.trek_history_export import send_trek_history_csv

    user_id = session["user_id"]

    send_trek_history_csv.delay(user_id)

    return jsonify({
        "message": "Your export has been queued. You will receive an email when your CSV is ready."
    }), 202