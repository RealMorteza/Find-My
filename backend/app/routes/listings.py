from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
from ..models import Role
from ..services.listing_service import create_listing, student_listings, get_student_detail, own_listings, mark_own_returned
from ..utils import roles_required, json_body

listings_bp = Blueprint("listings", __name__)

@listings_bp.post("")
@roles_required(Role.STUDENT)
def create():
    listing = create_listing(json_body(), current_user)
    return jsonify(listing=listing.to_dict()), 201

@listings_bp.get("")
@roles_required(Role.STUDENT)
def browse():
    listings = student_listings(request.args.get("q", ""))
    return jsonify(listings=[x.to_dict() for x in listings], count=len(listings),
                   message=None if listings else "No matching items found.")

@listings_bp.get("/mine")
@roles_required(Role.STUDENT)
def mine():
    listings = own_listings(current_user)
    return jsonify(listings=[x.to_dict() for x in listings], count=len(listings))

@listings_bp.get("/<int:listing_id>")
@roles_required(Role.STUDENT)
def details(listing_id):
    listing = get_student_detail(listing_id)
    return jsonify(listing=listing.to_dict(include_reporter=True))

@listings_bp.patch("/<int:listing_id>/return")
@roles_required(Role.STUDENT)
def mark_own_returned(listing_id):
    listing = mark_own_returned(listing_id, current_user)
    return jsonify(message="Listing marked as returned.", listing=listing.to_dict())
