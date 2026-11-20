from models import Users

def trek_to_dict(trek):
    return {
        "id": trek.id,
        "name": trek.name,
        "location": trek.location,
        "difficulty": trek.difficulty,
        "duration_days": trek.duration_days,
        "total_slots": trek.total_slots,
        "status": trek.status,
        "start_date": trek.start_date.strftime("%d %b %Y"),
        "end_date": trek.end_date.strftime("%d %b %Y"),
        "description": trek.description,
        "assigned_staff_id": trek.assigned_staff_id,
        "assigned_staff": Users.query.get(trek.assigned_staff_id).name
            if trek.assigned_staff_id
            else None,
        "created_at": trek.created_at
    }

def user_to_dict(user):
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "phone": user.phone,
        "role": user.role,
        "status": user.status,
        "created_at": user.created_at
    }

def booking_to_dict(booking):
    return {
        "id": booking.id,
        "user_id": booking.user_id,
        "trekker": user_to_dict(
            Users.query.get(booking.user_id)
        ),
        "trek_id": booking.trek_id,
        "booking_date": booking.booking_date.strftime("%d %b %Y"),
        "status": booking.status
    }