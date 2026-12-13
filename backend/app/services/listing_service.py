from datetime import date
from sqlalchemy import or_, func, update
from ..extensions import db
from ..models import Listing, ListingType, ListingStatus, Role, CATEGORIES
from ..errors import APIError
from .date_service import parse_item_date

STUDENT_UNAVAILABLE = "Listing not found or no longer available"

def validate_listing_payload(data):
    if not isinstance(data, dict):
        raise APIError(400, "VALIDATION_ERROR", "Invalid listing data.")
    errors = {}
    def clean(name):
        value = data.get(name)
        return value.strip() if isinstance(value, str) else ""
    # Accept both the canonical SRS API field names and the keys used by the
    # supplied Persian form (place/date). The stored model remains canonical.
    title = clean("title")
    description = clean("description") or clean("desc")
    location = clean("location") or clean("place")
    category = clean("category")
    category = {"الکترونیکی": "Electronics", "مدارک": "Documents", "پوشاک": "Clothing",
                "لوازم جانبی": "Accessories", "سایر": "Other"}.get(category, category)
    listing_type = clean("type").upper()
    if not 5 <= len(title) <= 100: errors["title"] = "Title must contain 5 to 100 characters."
    if not 15 <= len(description) <= 500: errors["description"] = "Description must contain 15 to 500 characters."
    if category not in CATEGORIES: errors["category"] = "Choose one of the predefined categories."
    if not 2 <= len(location) <= 100: errors["location"] = "Location must contain 2 to 100 characters."
    if listing_type not in ("LOST", "FOUND"): errors["type"] = "Type must be LOST or FOUND."
    try:
        item_date = parse_item_date(data.get("item_date", data.get("date")))
        if item_date > date.today(): errors["item_date"] = "Item date cannot be in the future."
    except ValueError as exc:
        errors["item_date"] = str(exc)
        item_date = None
    if errors:
        raise APIError(400, "VALIDATION_ERROR", "Please correct the listing fields.", errors)
    return {"title": title, "description": description, "category": category,
            "location": location, "type": ListingType[listing_type], "item_date": item_date}

def create_listing(data, student):
    values = validate_listing_payload(data)
    listing = Listing(**values, reporter_id=student.id, status=ListingStatus.ACTIVE, is_deleted=False)
    db.session.add(listing)
    db.session.commit()
    return listing

def student_listings(query=""):
    q = Listing.query.filter_by(status=ListingStatus.ACTIVE, is_deleted=False)
    term = (query or "").strip()
    if term:
        pattern = f"%{term}%"
        q = q.filter(or_(func.lower(Listing.title).like(func.lower(pattern)), func.lower(Listing.description).like(func.lower(pattern))))
    return q.order_by(Listing.created_at.desc(), Listing.id.desc()).all()

def own_listings(user):
    return Listing.query.filter_by(reporter_id=user.id, is_deleted=False).order_by(Listing.created_at.desc()).all()

def get_student_detail(listing_id):
    listing = Listing.query.filter_by(id=listing_id, status=ListingStatus.ACTIVE, is_deleted=False).first()
    if listing is None:
        raise APIError(404, "LISTING_UNAVAILABLE", STUDENT_UNAVAILABLE)
    return listing

def _load_manageable(listing_id):
    listing = db.session.get(Listing, listing_id)
    if listing is None or listing.is_deleted:
        raise APIError(404, "LISTING_NOT_FOUND", "Listing not found.")
    return listing

def mark_own_returned(listing_id, student):
    # BR12 precedence: existence/deleted, ownership, then current status.
    listing = _load_manageable(listing_id)
    if listing.reporter_id != student.id:
        raise APIError(403, "FORBIDDEN", "You can only update your own listings.")
    if listing.status == ListingStatus.RETURNED:
        raise APIError(409, "ALREADY_RETURNED", "This listing has already been marked as returned.")
    # Conditional UPDATE is the atomic transition: concurrent requests cannot both win.
    result = db.session.execute(update(Listing).where(
        Listing.id == listing_id, Listing.reporter_id == student.id,
        Listing.status == ListingStatus.ACTIVE, Listing.is_deleted.is_(False)
    ).values(status=ListingStatus.RETURNED))
    db.session.commit()
    if result.rowcount != 1:
        db.session.expire_all()
        current = _load_manageable(listing_id)
        if current.reporter_id != student.id:
            raise APIError(403, "FORBIDDEN", "You can only update your own listings.")
        raise APIError(409, "ALREADY_RETURNED", "This listing has already been marked as returned.")
    return db.session.get(Listing, listing_id)

def staff_listings(query=""):
    q = Listing.query.filter_by(is_deleted=False)
    term = (query or "").strip()
    if term:
        pattern = f"%{term}%"
        q = q.filter(or_(func.lower(Listing.title).like(func.lower(pattern)), func.lower(Listing.description).like(func.lower(pattern))))
    return q.order_by(Listing.created_at.desc(), Listing.id.desc()).all()

def staff_mark_returned(listing_id):
    listing = _load_manageable(listing_id)
    if listing.status == ListingStatus.RETURNED:
        raise APIError(409, "ALREADY_RETURNED", "This listing has already been marked as returned.")
    result = db.session.execute(update(Listing).where(
        Listing.id == listing_id, Listing.status == ListingStatus.ACTIVE,
        Listing.is_deleted.is_(False)
    ).values(status=ListingStatus.RETURNED))
    db.session.commit()
    if result.rowcount != 1:
        db.session.expire_all()
        current = _load_manageable(listing_id)
        if current.status == ListingStatus.RETURNED:
            raise APIError(409, "ALREADY_RETURNED", "This listing has already been marked as returned.")
        raise APIError(409, "STATE_CONFLICT", "Listing state changed; refresh and try again.")
    return db.session.get(Listing, listing_id)

def staff_soft_delete(listing_id):
    listing = _load_manageable(listing_id)
    result = db.session.execute(update(Listing).where(
        Listing.id == listing_id, Listing.is_deleted.is_(False)
    ).values(is_deleted=True))
    db.session.commit()
    if result.rowcount != 1:
        raise APIError(404, "LISTING_NOT_FOUND", "Listing not found.")
    return {"id": listing_id, "is_deleted": True}
