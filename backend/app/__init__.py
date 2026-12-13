import os
from pathlib import Path
from flask import Flask, jsonify, send_from_directory
from flask_login import LoginManager
from .config import Config
from .extensions import db, csrf
from .models import User
from .routes.auth import auth_bp
from .routes.listings import listings_bp
from .routes.staff import staff_bp
from .errors import APIError, register_error_handlers

login_manager = LoginManager()

@login_manager.user_loader
def load_user(user_id):
    try:
        return db.session.get(User, int(user_id))
    except (TypeError, ValueError):
        return None

@login_manager.unauthorized_handler
def unauthorized():
    return jsonify(error={"code": "UNAUTHORIZED", "message": "Authentication required."}), 401

def create_app(test_config=None):
    frontend_dir = Path(__file__).resolve().parents[2] / "code" / "userStoryTest" / "Submit-Ad"
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    os.makedirs(app.instance_path, exist_ok=True)
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    @app.get("/")
    def frontend_index():
        return send_from_directory(frontend_dir, "index.html")

    @app.get("/frontend/<path:filename>")
    def frontend_assets(filename):
        return send_from_directory(frontend_dir, filename)

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(listings_bp, url_prefix="/api/listings")
    app.register_blueprint(staff_bp, url_prefix="/api/staff/listings")
    register_error_handlers(app)

    @app.get("/api/health")
    def health():
        return jsonify(status="ok", service="Find My API")

    @app.get("/api/csrf-token")
    def csrf_token():
        from flask_wtf.csrf import generate_csrf
        return jsonify(csrf_token=generate_csrf())

    @app.cli.command("init-db")
    def init_db_command():
        """Create database tables."""
        with app.app_context():
            db.create_all()
        print("Find My database tables created.")

    @app.cli.command("create-user")
    def create_user_command():
        """Create a pre-registered account (registration is intentionally not public)."""
        import getpass
        from .models import Role
        from .services.auth_service import normalize_email
        name = input("Full name: ").strip()
        email = normalize_email(input("University email: "))
        role_text = input("Role (STUDENT/STAFF): ").strip().upper()
        password = getpass.getpass("Password (minimum 10 characters): ")
        if not name or len(name) > 100 or not email or len(email) > 255:
            raise SystemExit("Invalid name or email.")
        if role_text not in Role.__members__:
            raise SystemExit("Role must be STUDENT or STAFF.")
        if len(password) < 10:
            raise SystemExit("Password must contain at least 10 characters.")
        if User.query.filter_by(university_email=email).first():
            raise SystemExit("An account with this email already exists.")
        user = User(name=name, university_email=email, role=Role[role_text])
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        print(f"Created {role_text} account: {email}")

    return app
