from flask import Blueprint, jsonify, request, session
from werkzeug.security import check_password_hash, generate_password_hash

from config import db
from models import Users

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/api/auth/register", methods=["POST"])
def register():

    data = request.get_json()

    name = data.get("name")
    email = data.get("email")
    phone = data.get("phone")
    role = data.get("role")
    password = data.get("password")
    confirm_password = data.get("confirm_password")

    # Check required fields
    if not name or not email or not phone or not role or not password:
        return jsonify({
            "message": "All fields are required."
        }), 400

    # Check role
    if role not in ["trekker", "staff"]:
        return jsonify({
            "message": "Invalid registration role."
        }), 400

    # Check password confirmation
    if password != confirm_password:
        return jsonify({
            "message": "Passwords do not match."
        }), 400

    # Check if email already exists
    existing_user = Users.query.filter_by(email=email).first()

    if existing_user:
        return jsonify({
            "message": "An account with this email already exists."
        }), 409

    # Set account status
    if role == "trekker":
        status = "active"
    else:
        status = "staff_pending"

    # Create user
    user = Users(
        name=name,
        email=email,
        phone=phone,
        password_hash=generate_password_hash(password),
        role=role,
        status=status
    )

    # Save user

    db.session.add(user)
    db.session.commit()

    # Different response for trekker and staff
    if role == "trekker":
        return jsonify({
            "message": "Registration successful. You can now login."
        }), 201

    return jsonify({
        "message": "Registration successful. Please wait for admin approval before logging in."
    }), 201

@auth_bp.route("/api/auth/login", methods=["POST"])
def login():

    data = request.get_json()

    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({
            "message": "Email and password are required."
        }), 400

    user = Users.query.filter_by(email=email).first()

    if not user:
        return jsonify({
            "message": "Invalid email or password."
        }), 401

    if not check_password_hash(user.password_hash, password):
        return jsonify({
            "message": "Invalid email or password."
        }), 401

    if user.status == "blacklisted":
        return jsonify({
            "message": "Your account has been blacklisted."
        }), 403

    if user.role == "staff" and user.status != "staff_approved":
        return jsonify({
            "message": "Your staff account has not been approved yet."
        }), 403

    session["user_id"] = user.id
    session["role"] = user.role

    return jsonify({
        "message": "Login successful.",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role
        }
    }), 200

@auth_bp.route("/api/auth/logout", methods=["POST"])
def logout():
    session.clear()

    return jsonify({
        "message": "Logout successful."
    }), 200