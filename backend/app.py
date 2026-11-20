import os
from flask import Flask
from config import Config, db, mail, cache
from werkzeug.security import generate_password_hash
from routes import auth_bp, admin_bp, staff_bp, user_bp, home_bp
from flask_cors import CORS
app = Flask(__name__)

app.config.from_object(Config)

CORS(
    app,
    resources={
        r"/api/*": {
            "origins": [
                "http://localhost:5173",
                os.getenv("FRONTEND_URL", "")
            ]
        }
    },
    supports_credentials=True
)

db.init_app(app)
mail.init_app(app)
cache.init_app(app)

from models import Users, Treks, Bookings

app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(staff_bp)
app.register_blueprint(user_bp)
app.register_blueprint(home_bp)

with app.app_context():
    db.create_all()

    admin = Users.query.filter_by(role="admin").first()

    if not admin:
        admin = Users(
            name="Admin",
            email="24f2005691@ds.study.iitm.ac.in",
            password_hash=generate_password_hash("admin123"),
            role="admin",
            status="active"
        )

        db.session.add(admin)
        db.session.commit()

if __name__ == "__main__":
    app.run()