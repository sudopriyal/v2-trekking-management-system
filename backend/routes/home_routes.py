from flask import Blueprint, jsonify
from models import Users, Treks
from config import cache

home_bp = Blueprint('home', __name__)


@home_bp.route('/api/home/statistics', methods=['GET'])
@cache.cached(timeout=300, key_prefix="home_statistics")
def home_statistics():

    available_treks = Treks.query.filter_by(
        status='open'
    ).count()

    registered_trekkers = Users.query.filter(
        Users.role == 'trekker',
        Users.status != 'blacklisted'
    ).count()

    staff_members = Users.query.filter_by(
        role='staff',
        status='staff_approved'
    ).count()

    successful_treks = Treks.query.filter_by(
        status='completed'
    ).count()

    return jsonify({
        'available_treks': available_treks,
        'registered_trekkers': registered_trekkers,
        'staff_members': staff_members,
        'successful_treks': successful_treks
    }), 200