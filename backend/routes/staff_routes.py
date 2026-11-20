from flask import Blueprint, jsonify, request, session
from config import db, cache
from utils.cache_utils import invalidate_cache
from models import Users, Treks, Bookings
from utils.decorators import staff_required, only_staff_required
from sqlalchemy import func
from utils.helper import trek_to_dict, booking_to_dict
from datetime import date

staff_bp = Blueprint("staff", __name__, url_prefix="/api/staff")


@staff_bp.route("/dashboard/<int:user_id>", methods=["GET"])
@staff_required("user_id")
@cache.cached(timeout=120, key_prefix=lambda: f"staff_dashboard:{request.path}")
def dashboard(user_id):

    user = Users.query.get_or_404(user_id)

    # Fetch all treks assigned to the staff member
    treks = (
        Treks.query
        .filter_by(assigned_staff_id=user_id)
        .order_by(Treks.start_date.asc())
        .all()
    )

    trek_ids = [trek.id for trek in treks]

    # Get participant counts for all assigned treks
    participant_counts = {}

    if trek_ids:
        results = (
            db.session.query(
                Bookings.trek_id,
                func.count(Bookings.id)
            )
            .filter(
                Bookings.trek_id.in_(trek_ids),
                Bookings.status.in_(["booked", "completed"])
            )
            .group_by(Bookings.trek_id)
            .all()
        )

        participant_counts = dict(results)

    # Separate treks according to their status
    upcoming_treks = []
    open_treks = []
    closed_treks = []
    completed_treks = []

    for trek in treks:

        trek_data = trek_to_dict(trek)

        trek_data["participant_count"] = participant_counts.get(
            trek.id, 0
        )

        if trek.status == "pending":
            upcoming_treks.append(trek_data)

        elif trek.status == "open":
            open_treks.append(trek_data)

        elif trek.status == "closed":
            closed_treks.append(trek_data)

        elif trek.status == "completed":
            completed_treks.append(trek_data)

    # Dashboard statistics
    assigned_count = len(treks)

    upcoming_count = len(upcoming_treks)

    # Active includes open and closed treks
    active_count = (
        len(open_treks)
        + len(closed_treks)
    )

    completed_count = len(completed_treks)

    # Total non-cancelled participants across assigned treks
    participant_count = sum(participant_counts.values())

    return jsonify({

        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role
        },

        "statistics": {
            "assigned_count": assigned_count,
            "upcoming_count": upcoming_count,
            "active_count": active_count,
            "completed_count": completed_count,
            "participant_count": participant_count
        },

        "treks": {
            "upcoming": upcoming_treks,
            "open": open_treks,
            "closed": closed_treks,
            "completed": completed_treks
        }

    }), 200


@staff_bp.route("/manage-trek/<int:trek_id>", methods=["GET", "POST"])
@only_staff_required
def manage_trek(trek_id):

    # Get trek
    trek = Treks.query.get(trek_id)

    if not trek:
        return jsonify({"error": "Trek not found."}), 404

    staff_id = session.get("user_id")

    if trek.assigned_staff_id != staff_id:
        return jsonify({
            "error": "You are not assigned to this trek."
        }), 403

    if request.method == "GET":

        bookings = Bookings.query.filter_by(
            trek_id=trek_id
        ).all()

        # Total participants (booked + completed)
        participant_count = Bookings.query.filter(
            Bookings.trek_id == trek_id,
            Bookings.status.in_(["booked", "completed"])
        ).count()

        # Cancelled participants
        cancelled_participants = Bookings.query.filter_by(
            trek_id=trek_id,
            status="cancelled"
        ).count()

        # Currently active participants
        active_participants = Bookings.query.filter_by(
            trek_id=trek_id,
            status="booked"
        ).count()

        # Remaining slots
        remaining_slots = max(
            trek.total_slots - active_participants, 0
        )

        return jsonify({

            "trek": trek_to_dict(trek),

            "bookings": [
                booking_to_dict(booking)
                for booking in bookings
            ],

            "participant_count": participant_count,
            "cancelled_participants": cancelled_participants,
            "active_participants": active_participants,
            "remaining_slots": remaining_slots

        }), 200

    if request.method == "POST":

        if trek.status in ["closed", "completed"]:
            return jsonify({
                "error": "Slots cannot be updated for a closed or completed trek."
            }), 400
        
        data = request.get_json(silent=True) or {}

        total_slots = data.get("total_slots")

        try:
            if isinstance(total_slots, bool):
                raise ValueError

            total_slots = int(total_slots)

        except (ValueError, TypeError):
            return jsonify({
                "error": "Please enter a valid number of slots."
            }), 400

        if total_slots <= 0:
            return jsonify({
                "error": "Total slots must be greater than zero."
            }), 400
        
        participant_count = Bookings.query.filter(
            Bookings.trek_id == trek_id,
            Bookings.status.in_(["booked", "completed"])
        ).count()

        if total_slots < participant_count:
            return jsonify({
                "error": (
                    f"Total slots cannot be less than "
                    f"the existing {participant_count} participants."
                )
            }), 400

        # Update total slots
        trek.total_slots = total_slots

        db.session.commit()
        invalidate_cache()

        # Fetch updated bookings
        bookings = Bookings.query.filter_by(
            trek_id=trek_id
        ).all()

        # Updated participant counts
        participant_count = Bookings.query.filter(
            Bookings.trek_id == trek_id,
            Bookings.status.in_(["booked", "completed"])
        ).count()

        cancelled_participants = Bookings.query.filter_by(
            trek_id=trek_id,
            status="cancelled"
        ).count()

        active_participants = Bookings.query.filter_by(
            trek_id=trek_id,
            status="booked"
        ).count()

        remaining_slots = max(
            trek.total_slots - active_participants, 0
        )

        return jsonify({

            "message": "Available slots updated successfully.",

            "trek": trek_to_dict(trek),

            "bookings": [
                booking_to_dict(booking)
                for booking in bookings
            ],

            "participant_count": participant_count,

            "cancelled_participants": cancelled_participants,

            "active_participants": active_participants,

            "remaining_slots": remaining_slots

        }), 200

@staff_bp.route("/open-registrations/<int:trek_id>", methods=["POST"])
@only_staff_required
def open_registrations(trek_id):

    trek = Treks.query.get_or_404(trek_id)

    staff_id = session.get("user_id")

    if trek.assigned_staff_id != staff_id:
        return jsonify({
            "success": False,
            "message": "You are not assigned to this trek."
        }), 403

    if trek.status != "pending":
        return jsonify({
            "success": False,
            "message": "Only pending treks can be opened."
        }), 400

    if trek.start_date <= date.today():
        return jsonify({
            "success": False,
            "message": "Registrations cannot be opened on or after the trek start date."
        }), 400

    trek.status = "open"
    db.session.commit()
    invalidate_cache()

    return jsonify({
        "success": True,
        "message": "Registrations opened successfully.",
        "trek": trek_to_dict(trek)
    }), 200

@staff_bp.route("/close-registrations/<int:trek_id>", methods=["POST"])
@only_staff_required
def close_registrations(trek_id):

    trek = Treks.query.get_or_404(trek_id)

    staff_id = session.get("user_id")

    if trek.assigned_staff_id != staff_id:
        return jsonify({
            "success": False,
            "message": "You are not assigned to this trek."
        }), 403

    if trek.status != "open":
        return jsonify({
            "success": False,
            "message": "Only open treks can be closed."
        }), 400

    trek.status = "closed"
    db.session.commit()
    invalidate_cache()

    return jsonify({
        "success": True,
        "message": "Registrations closed successfully.",
        "trek": trek_to_dict(trek)
    }), 200

@staff_bp.route("/mark-completed/<int:trek_id>", methods=["POST"])
@only_staff_required
def mark_completed(trek_id):

    trek = Treks.query.get_or_404(trek_id)

    staff_id = session.get("user_id")

    if trek.assigned_staff_id != staff_id:
        return jsonify({
            "success": False,
            "message": "You are not assigned to this trek."
        }), 403

    if trek.status == "completed":
        return jsonify({
            "success": False,
            "message": "This trek has already been marked as completed."
        }), 400

    if trek.status != "closed":
        return jsonify({
            "success": False,
            "message": "Only closed treks can be marked as completed."
        }), 400

    if trek.end_date >= date.today():
        return jsonify({
            "success": False,
            "message": "A trek can only be marked as completed after its end date."
        }), 400

    trek.status = "completed"

    Bookings.query.filter_by(
        trek_id=trek.id,
        status="booked"
    ).update(
        {"status": "completed"},
        synchronize_session=False
    )

    db.session.commit()
    invalidate_cache()

    return jsonify({
        "success": True,
        "message": "Trek marked as completed successfully.",
        "trek": trek_to_dict(trek)
    }), 200

@staff_bp.route("/trek-history/<int:user_id>", methods=["GET"])
@staff_required("user_id")
@cache.cached(timeout=120, key_prefix=lambda: f"staff_trek_history:{request.path}")
def trek_history(user_id):

    user = Users.query.get_or_404(user_id)

    # Fetch all completed treks assigned to this staff member
    completed_treks = (
        Treks.query
        .filter_by(
            assigned_staff_id=user_id,
            status="completed"
        )
        .order_by(Treks.start_date.desc())
        .all()
    )

    trek_ids = [trek.id for trek in completed_treks]

    participant_counts = {}

    if trek_ids:
        results = (
            db.session.query(
                Bookings.trek_id,
                func.count(Bookings.id)
            )
            .filter(
                Bookings.trek_id.in_(trek_ids),
                Bookings.status == "completed"
            )
            .group_by(Bookings.trek_id)
            .all()
        )

        participant_counts = dict(results)

    trek_list = []

    for trek in completed_treks:
        trek_data = trek_to_dict(trek)
        trek_data["participant_count"] = participant_counts.get(trek.id, 0)
        trek_list.append(trek_data)

    return jsonify({
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role
        },
        "statistics": {
            "completed_count": len(trek_list)
        },
        "treks": trek_list
    }), 200

@staff_bp.route("/profile/<int:user_id>", methods=["GET"])
@staff_required("user_id")
def staff_profile(user_id):

    user = Users.query.get_or_404(user_id)

    today = date.today()

    user_data = {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "phone": user.phone,
        "role": user.role,
        "status": user.status,
        "created_at": (
            user.created_at.isoformat()
            if user.created_at
            else None
        )
    }

    active_treks_count = Treks.query.filter(
        Treks.assigned_staff_id == user.id,
        Treks.start_date <= today,
        Treks.end_date >= today,
        Treks.status != "completed"
    ).count()

    upcoming_treks_count = Treks.query.filter(
        Treks.assigned_staff_id == user.id,
        Treks.start_date > today,
        Treks.status != "completed"
    ).count()

    assisted_treks_count = Treks.query.filter_by(
        assigned_staff_id=user.id,
        status="completed"
    ).count()

    user_data["active_treks_count"] = active_treks_count
    user_data["upcoming_treks_count"] = upcoming_treks_count
    user_data["assisted_treks_count"] = assisted_treks_count

    return jsonify({
        "user": user_data
    }), 200


@staff_bp.route("/profile/<int:user_id>", methods=["PUT"])
@staff_required("user_id")
def edit_staff_profile(user_id):

    user = Users.query.get_or_404(user_id)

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