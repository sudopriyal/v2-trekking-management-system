from flask import Blueprint, jsonify, request
from utils.decorators import admin_required
from config import db, cache
from utils.cache_utils import invalidate_cache
from models import Users, Treks, Bookings
from utils.helper import user_to_dict, trek_to_dict, booking_to_dict
from datetime import datetime, date

admin_bp = Blueprint("admin", __name__)

@admin_bp.route('/api/admin/dashboard', methods=["GET"])
@admin_required
@cache.cached(timeout=300, key_prefix="admin_dashboard")
def dashboard():

    total_treks = Treks.query.filter(
        Treks.status.in_(["open", "closed", "pending"])
    ).count()

    open_treks = Treks.query.filter_by(
        status="open"
    ).count()

    total_bookings  = Bookings.query.filter(
        Bookings.status == "booked"
    ).count()

    cancelled_bookings = Bookings.query.filter_by(
        status="cancelled"
    ).count()

    total_trekkers = Users.query.filter(
        Users.role == "trekker",
        Users.status != "blacklisted"
    ).count()

    blacklisted_trekkers = Users.query.filter(
        Users.role == "trekker",
        Users.status == "blacklisted"
    ).count()


    total_staff = Users.query.filter(
        Users.status == "staff_approved"
    ).count()

    staff_pending = Users.query.filter(
        Users.role == "staff",
        Users.status == "staff_pending"
    ).count()

    return jsonify({
        "total_treks": total_treks,
        "open_treks": open_treks,

        "total_bookings": total_bookings,
        "cancelled_bookings": cancelled_bookings,

        "total_trekkers": total_trekkers,
        "blacklisted_trekkers": blacklisted_trekkers,

        "total_staff": total_staff,
        "staff_pending": staff_pending
    })

@admin_bp.route('/api/admin/manage-staff', methods=["GET"])
@admin_required
def manage_staff():

    staff_registrations_list = Users.query.filter_by(status="staff_pending", role="staff").all()
    active_staff_list = Users.query.filter_by(status="staff_approved", role="staff").all()
    rejected_staff_list = Users.query.filter_by(status="staff_rejected", role="staff").all()
    blacklisted_staff_list = Users.query.filter_by(status="blacklisted", role="staff").all()

    return jsonify({
        "registrations": [
            user_to_dict(staff)
            for staff in staff_registrations_list
        ],

        "active_staff": [
            user_to_dict(staff)
            for staff in active_staff_list
        ],

        "rejected_staff": [
            user_to_dict(staff)
            for staff in rejected_staff_list
        ],

        "blacklisted_staff": [
            user_to_dict(staff)
            for staff in blacklisted_staff_list
        ]
    })

@admin_bp.route('/api/admin/manage-trekkers', methods=["GET"])
@admin_required
def manage_trekkers():
    active_trekkers = Users.query.filter_by(status="active", role="trekker").all()
    blacklisted_trekkers = Users.query.filter_by(status="blacklisted", role="trekker").all()
    return jsonify({
        "active_trekkers": [
            user_to_dict(trekker)
            for trekker in active_trekkers
        ],
        "blacklisted_trekkers": [
            user_to_dict(trekker)
            for trekker in blacklisted_trekkers
        ]
    })

@admin_bp.route('/api/admin/manage-treks')
@admin_required
@cache.cached(timeout=300, key_prefix="admin_manage_treks")
def manage_treks():
    open_treks = Treks.query.filter_by(status="open")
    upcoming_treks = Treks.query.filter_by(status="pending")
    closed_treks = Treks.query.filter_by(status="closed")
    completed_treks = Treks.query.filter_by(status="completed")

    return jsonify({
        "open_treks": [
            trek_to_dict(trek)
            for trek in open_treks
        ],
        "upcoming_treks": [
            trek_to_dict(trek)
            for trek in upcoming_treks
        ],
        "closed_treks": [
            trek_to_dict(trek)
            for trek in closed_treks
        ],
        "completed_treks": [
            trek_to_dict(trek)
            for trek in completed_treks
        ]
    })

@admin_bp.route('/api/admin/active-staff')
@admin_required
@cache.cached(timeout=300, key_prefix="admin_active_staff")
def active_staff():

    active_staff_list = Users.query.filter_by(
        role="staff",
        status="staff_approved"
    ).all()

    return jsonify({
        "active_staff_list": [
            user_to_dict(staff)
            for staff in active_staff_list
        ]
    })

@admin_bp.route('/api/admin/add-trek', methods=['POST'])
@admin_required
def add_trek():

    name = request.form.get("name").strip()
    location = request.form.get("location").strip()
    difficulty = request.form.get("difficulty")

    duration_days = int(request.form.get("duration_days"))
    total_slots = int(request.form.get("total_slots"))

    start_date = datetime.strptime(
        request.form.get("start_date"),
        "%Y-%m-%d"
    ).date()

    end_date = datetime.strptime(
        request.form.get("end_date"),
        "%Y-%m-%d"
    ).date()

    description = request.form.get("description").strip()

    assigned_staff_id = request.form.get("assigned_staff_id")

    if assigned_staff_id:
        assigned_staff_id = int(assigned_staff_id)
    else:
        assigned_staff_id = None

    if end_date < start_date:
        return jsonify({
            "message": "End date cannot be before start date."
        }), 400

    if start_date < date.today():
        return jsonify({
            "message": "Trek start date cannot be in the past."
        }), 400

    if total_slots <= 0:
        return jsonify({
            "message": "Available slots must be greater than 0."
        }), 400

    if duration_days <= 0:
        return jsonify({
            "message": "Duration must be greater than 0 days."
        }), 400

    new_trek = Treks(
        name=name,
        location=location,
        difficulty=difficulty,
        duration_days=duration_days,
        total_slots=total_slots,
        start_date=start_date,
        end_date=end_date,
        description=description,
        assigned_staff_id=assigned_staff_id
    )

    db.session.add(new_trek)
    db.session.commit()
    invalidate_cache()

    return jsonify({
        "message": "Trek created successfully."
    }), 201

@admin_bp.route('/api/admin/edit-trek/<int:trek_id>', methods=['GET', 'POST'])
@admin_required
def edit_trek(trek_id):

    trek = Treks.query.get_or_404(trek_id)

    if request.method == "POST":

        if trek.status != "pending":
            return jsonify({
                "message": "Only pending treks can be edited."
            }), 400

        name = request.form.get("name").strip()
        location = request.form.get("location").strip()
        difficulty = request.form.get("difficulty")

        duration_days = int(request.form.get("duration_days"))
        total_slots = int(request.form.get("total_slots"))

        start_date = datetime.strptime(
            request.form.get("start_date"),
            "%Y-%m-%d"
        ).date()

        end_date = datetime.strptime(
            request.form.get("end_date"),
            "%Y-%m-%d"
        ).date()

        description = request.form.get("description").strip()

        assigned_staff_id = request.form.get("assigned_staff_id")

        if assigned_staff_id:
            assigned_staff_id = int(assigned_staff_id)
        else:
            assigned_staff_id = None

        if end_date < start_date:
            return jsonify({
                "message": "End date cannot be before start date."
            }), 400

        if start_date < date.today():
            return jsonify({
                "message": "Trek start date cannot be in the past."
            }), 400


        if total_slots <= 0:
            return jsonify({
                "message": "Available slots must be greater than 0."
            }), 400

        if duration_days <= 0:
            return jsonify({
                "message": "Duration must be greater than 0 days."
            }), 400

        trek.name = name
        trek.location = location
        trek.difficulty = difficulty
        trek.duration_days = duration_days
        trek.total_slots = total_slots
        trek.start_date = start_date
        trek.end_date = end_date
        trek.description = description
        trek.assigned_staff_id = assigned_staff_id

        db.session.commit()
        invalidate_cache()

        return jsonify({
            "message": "Trek updated successfully."
        })

    return jsonify({
        "id": trek.id,
        "name": trek.name,
        "location": trek.location,
        "difficulty": trek.difficulty,
        "duration_days": trek.duration_days,
        "total_slots": trek.total_slots,
        "assigned_staff_id": trek.assigned_staff_id,
        "start_date": trek.start_date.isoformat(),
        "end_date": trek.end_date.isoformat(),
        "description": trek.description,
        "status": trek.status
    })

@admin_bp.route('/api/admin/open-registrations/<int:trek_id>', methods=['POST'])
@admin_required
def open_registrations(trek_id):

    trek = Treks.query.get_or_404(trek_id)

    if trek.status != "pending":
        return jsonify({
            "success": False,
            "message": "Only pending treks can be opened."
        }), 400

    if not trek.assigned_staff_id:
        return jsonify({
            "success": False,
            "message": "Assign staff to the trek first."
        }), 400

    today = date.today()

    if trek.start_date <= today:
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

@admin_bp.route('/api/admin/close-registrations/<int:trek_id>', methods=['POST'])
@admin_required
def close_registrations(trek_id):

    trek = Treks.query.get_or_404(trek_id)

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

@admin_bp.route('/api/admin/mark-completed/<int:trek_id>', methods=['POST'])
@admin_required
def mark_completed(trek_id):

    trek = Treks.query.get_or_404(trek_id)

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
            "message": "A trek can only be marked completed after its end date."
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

@admin_bp.route('/api/admin/delete-trek/<int:trek_id>', methods=['DELETE'])
@admin_required
def delete_trek(trek_id):

    trek = Treks.query.get_or_404(trek_id)

    active_bookings = Bookings.query.filter_by(
        trek_id=trek.id,
        status="booked"
    ).count()

    if active_bookings > 0:
        return jsonify({
            "success": False,
            "message": "This trek cannot be deleted because it has existing bookings."
        }), 400

    db.session.delete(trek)
    db.session.commit()
    invalidate_cache()

    return jsonify({
        "success": True,
        "message": "Trek deleted successfully."
    }), 200

@admin_bp.route('/api/admin/manage-user/<int:user_id>')
@admin_required
def manage_user(user_id):

    user = Users.query.get_or_404(user_id)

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

    today = date.today()

    # TREKKER STATISTICS
    if user.role == "trekker":

        # Active trekker
        if user.status == "active":

            total_bookings = Bookings.query.filter_by(
                user_id=user.id
            ).count()

            user_data["total_bookings"] = total_bookings

        # Active and blacklisted trekkers
        if user.status in ["active", "blacklisted"]:

            completed_treks = Bookings.query.filter_by(
                user_id=user.id,
                status="completed"
            ).count()

            user_data["completed_treks"] = completed_treks

        # STAFF STATISTICS
    elif user.role == "staff":

        # Approved staff
        if user.status == "staff_approved":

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

        # Blacklisted staff
        elif user.status == "blacklisted":

            assisted_treks_count = Treks.query.filter_by(
                assigned_staff_id=user.id,
                status="completed"
            ).count()

            user_data["assisted_treks_count"] = assisted_treks_count

        # STAFF ASSIGNED TREKS & HISTORY
        if user.status in ["staff_approved", "blacklisted"]:

            pending_treks = Treks.query.filter_by(
                assigned_staff_id=user.id,
                status="pending"
            ).order_by(Treks.start_date.asc()).all()

            open_treks = Treks.query.filter_by(
                assigned_staff_id=user.id,
                status="open"
            ).order_by(Treks.start_date.asc()).all()

            closed_treks = Treks.query.filter_by(
                assigned_staff_id=user.id,
                status="closed"
            ).order_by(Treks.start_date.asc()).all()

            assigned_treks = pending_treks + open_treks + closed_treks

            user_data["assigned_treks"] = [
                trek_to_dict(trek) for trek in assigned_treks
            ]

            completed_treks = Treks.query.filter_by(
                assigned_staff_id=user.id,
                status="completed"
            ).order_by(Treks.end_date.desc()).all()

            user_data["trek_history"] = [
                trek_to_dict(trek) for trek in completed_treks
            ]
            
    return jsonify({
        "user": user_data
    }), 200

# APPROVE STAFF
@admin_bp.route('/api/admin/approve-staff/<int:staff_id>', methods=['POST'])
@admin_required
def approve_staff(staff_id):

    staff = Users.query.filter_by(
        id=staff_id,
        role="staff"
    ).first()

    if not staff:
        return jsonify({
            "message": "User not found."
        }), 404

    if staff.status == "blacklisted":
        return jsonify({
            "message": "Blacklisted staff cannot be approved."
        }), 400

    if staff.status == "staff_approved":
        return jsonify({
            "message": "Staff is already approved."
        }), 400

    staff.status = "staff_approved"
    db.session.commit()
    invalidate_cache()

    return jsonify({
        "message": "Staff approved successfully.",
        "status": staff.status
    }), 200


# REJECT STAFF
@admin_bp.route('/api/admin/reject-staff/<int:staff_id>', methods=['POST'])
@admin_required
def reject_staff(staff_id):

    staff = Users.query.filter_by(
        id=staff_id,
        role="staff"
    ).first()

    if not staff:
        return jsonify({
            "message": "User not found."
        }), 404

    if staff.status == "blacklisted":
        return jsonify({
            "message": "Blacklisted staff cannot be modified."
        }), 400

    if staff.status != "staff_pending":
        return jsonify({
            "message": "Only pending staff can be rejected."
        }), 400

    staff.status = "staff_rejected"
    db.session.commit()
    invalidate_cache()

    return jsonify({
        "message": "Staff registration rejected.",
        "status": staff.status
    }), 200


# BLACKLIST USER
@admin_bp.route('/api/admin/blacklist-user/<int:user_id>', methods=['POST'])
@admin_required
def blacklist_user(user_id):

    user = Users.query.filter(
        Users.id == user_id,
        Users.role.in_(["staff", "trekker"])
    ).first()

    # Check if user exists
    if not user:
        return jsonify({
            "message": "User not found."
        }), 404

    # Check if already blacklisted
    if user.status == "blacklisted":
        return jsonify({
            "message": "User is already blacklisted."
        }), 400

    today = date.today()

    # TREKKER: Cancel upcoming bookings
    if user.role == "trekker":

        upcoming_bookings = Bookings.query.join(
            Treks, Bookings.trek_id == Treks.id
        ).filter(
            Bookings.user_id == user.id,
            Bookings.status == "booked",
            Treks.start_date >= today
        ).all()

        for booking in upcoming_bookings:
            booking.status = "cancelled"

    # STAFF: Check for active or upcoming assigned treks
    elif user.role == "staff":

        assigned_treks = Treks.query.filter(
            Treks.assigned_staff_id == user.id,
            Treks.end_date >= today,
            Treks.status != "completed"
        ).all()

        if assigned_treks:
            return jsonify({
                "message": "Please reassign all active and upcoming treks before blacklisting this staff member."
            }), 400

    # Blacklist user
    user.status = "blacklisted"

    try:
        db.session.commit()
        invalidate_cache()

        return jsonify({
            "message": "User blacklisted successfully.",
            "status": user.status
        }), 200

    except Exception:
        db.session.rollback()

        return jsonify({
            "message": "An error occurred while blacklisting the user."
        }), 500

@admin_bp.route('/api/admin/manage-trek/<int:trek_id>', methods=['GET'])
@admin_required
def manage_trek(trek_id):

    trek = Treks.query.get_or_404(trek_id)

    # Count cancelled bookings
    cancelled_participants = Bookings.query.filter_by(
        trek_id=trek.id,
        status="cancelled"
    ).count()

    # Count active bookings (booked + completed)
    active_participants = Bookings.query.filter(
        Bookings.trek_id == trek.id,
        Bookings.status.in_(["booked", "completed"])
    ).count()

    # Count all participants, including cancelled bookings
    participant_count = active_participants + cancelled_participants

    # Calculate remaining slots
    remaining_slots = trek.total_slots - active_participants

    # Fetch approved staff
    approved_staff = Users.query.filter_by(
        role="staff",
        status="staff_approved"
    ).all()

    # Assigned staff
    assigned_staff = None

    if trek.assigned_staff_id:
        assigned_staff = Users.query.get(trek.assigned_staff_id)

    bookings = Bookings.query.filter_by(
        trek_id=trek.id
    ).all()

    return jsonify({
        "trek": trek_to_dict(trek),
        "participant_count": participant_count,
        "cancelled_participants": cancelled_participants,
        "active_participants": active_participants,
        "remaining_slots": remaining_slots,
        "bookings": [
            booking_to_dict(booking) for booking in bookings
        ],
        "approved_staff": [
            user_to_dict(staff) for staff in approved_staff
        ],
        "assigned_staff": user_to_dict(assigned_staff)
            if assigned_staff else None
    }), 200

@admin_bp.route('/api/admin/manage-bookings', methods=['GET'])
@admin_required
def manage_bookings():
    open_treks = Treks.query.filter_by(status='open').all()
    closed_treks = Treks.query.filter_by(status='closed').all()
    completed_treks = Treks.query.filter_by(status='completed').all()

    return jsonify({
        'open_treks': [trek_to_dict(trek) for trek in open_treks],
        'closed_treks': [trek_to_dict(trek) for trek in closed_treks],
        'completed_treks': [trek_to_dict(trek) for trek in completed_treks]
    }), 200


@admin_bp.route('/api/admin/manage-trek-bookings/<int:trek_id>', methods=['GET'])
@admin_required
def manage_trek_bookings(trek_id):

    trek = Treks.query.get_or_404(trek_id)

    # Count cancelled bookings
    cancelled_participants = Bookings.query.filter_by(
        trek_id=trek.id,
        status="cancelled"
    ).count()

    # Count active bookings (booked + completed)
    active_participants = Bookings.query.filter(
        Bookings.trek_id == trek.id,
        Bookings.status.in_(["booked", "completed"])
    ).count()

    # Count all participants, including cancelled bookings
    participant_count = active_participants + cancelled_participants

    # Calculate remaining slots
    remaining_slots = trek.total_slots - active_participants

    # Fetch approved staff
    approved_staff = Users.query.filter_by(
        role="staff",
        status="staff_approved"
    ).all()

    # Assigned staff
    assigned_staff = None

    if trek.assigned_staff_id:
        assigned_staff = Users.query.get(trek.assigned_staff_id)

    bookings = Bookings.query.filter_by(
        trek_id=trek.id
    ).all()

    return jsonify({
        "trek": trek_to_dict(trek),
        "participant_count": participant_count,
        "cancelled_participants": cancelled_participants,
        "active_participants": active_participants,
        "remaining_slots": remaining_slots,
        "bookings": [
            booking_to_dict(booking) for booking in bookings
        ],
        "approved_staff": [
            user_to_dict(staff) for staff in approved_staff
        ],
        "assigned_staff": user_to_dict(assigned_staff)
            if assigned_staff else None
    }), 200