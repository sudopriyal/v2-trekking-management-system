from functools import wraps
from flask import session, jsonify


def admin_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:
            return jsonify({
                "message": "Please log in first."
            }), 401

        if session.get("role") != "admin":
            return jsonify({
                "message": "Access denied."
            }), 403

        return func(*args, **kwargs)

    return wrapper


def only_staff_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:
            return jsonify({
                "message": "Please log in first."
            }), 401

        if session.get("role") != "staff":
            return jsonify({
                "message": "Access denied."
            }), 403

        return func(*args, **kwargs)

    return wrapper


def staff_required(route_param):
    def decorator(f):

        @wraps(f)
        def decorated_function(*args, **kwargs):

            if "user_id" not in session:
                return jsonify({
                    "message": "Please log in first."
                }), 401

            if session.get("role") != "staff":
                return jsonify({
                    "message": "Access denied."
                }), 403

            if kwargs.get(route_param) != session["user_id"]:
                return jsonify({
                    "message": "You are not authorized to access this page."
                }), 403

            return f(*args, **kwargs)

        return decorated_function

    return decorator


def trekker_required(route_param):
    def decorator(f):

        @wraps(f)
        def decorated_function(*args, **kwargs):

            if "user_id" not in session:
                return jsonify({
                    "message": "Please log in first."
                }), 401

            if session.get("role") != "trekker":
                return jsonify({
                    "message": "Access denied."
                }), 403

            if kwargs.get(route_param) != session["user_id"]:
                return jsonify({
                    "message": "You are not authorized to access this page."
                }), 403

            return f(*args, **kwargs)

        return decorated_function

    return decorator


def only_trekker_required(view_function):
    @wraps(view_function)
    def decorated_function(*args, **kwargs):

        if "user_id" not in session:
            return jsonify({
                "message": "Please log in first."
            }), 401

        if session.get("role") != "trekker":
            return jsonify({
                "message": "You are not authorized to view this page."
            }), 403

        return view_function(*args, **kwargs)

    return decorated_function