import pytest
from app import create_app
from app.extensions import db
from app.models import User, Role, Listing, ListingType, ListingStatus
from datetime import date

@pytest.fixture()
def app():
    app = create_app({"TESTING": True, "SECRET_KEY": "test-secret", "SQLALCHEMY_DATABASE_URI": "sqlite://", "WTF_CSRF_ENABLED": False, "WTF_CSRF_CHECK_DEFAULT": False})
    with app.app_context():
        db.create_all()
        student = User(name="Student One", university_email="student@uni.edu", role=Role.STUDENT)
        student.set_password("Student-password-1")
        staff = User(name="Staff One", university_email="staff@uni.edu", role=Role.STAFF)
        staff.set_password("Staff-password-1")
        other = User(name="Student Two", university_email="other@uni.edu", role=Role.STUDENT)
        other.set_password("Other-password-1")
        db.session.add_all([student, staff, other])
        db.session.commit()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture()
def client(app):
    return app.test_client()

def login(client, email="student@uni.edu", password="Student-password-1"):
    return client.post("/api/auth/login", json={"university_email": email, "password": password})

def make_listing(app, reporter_id=1, status=ListingStatus.ACTIVE, deleted=False):
    with app.app_context():
        item = Listing(title="Blue laptop bag", description="A blue laptop bag with a small silver tag.", category="Accessories", type=ListingType.LOST, location="Library", item_date=date.today(), reporter_id=reporter_id, status=status, is_deleted=deleted)
        db.session.add(item); db.session.commit()
        return item.id
