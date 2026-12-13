from flask import jsonify
from flask_wtf.csrf import CSRFError

class APIError(Exception):
    def __init__(self, status, code, message, fields=None):
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message
        self.fields = fields

def register_error_handlers(app):
    @app.errorhandler(CSRFError)
    def handle_csrf_error(_error):
        return jsonify(error={"code": "CSRF_FAILED", "message": "CSRF token is missing, invalid, or expired."}), 400

    @app.errorhandler(APIError)
    def handle_api_error(error):
        body = {"error": {"code": error.code, "message": error.message}}
        if error.fields:
            body["error"]["fields"] = error.fields
        return jsonify(body), error.status

    @app.errorhandler(400)
    def bad_request(_error):
        return jsonify(error={"code": "BAD_REQUEST", "message": "Invalid request."}), 400

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify(error={"code": "NOT_FOUND", "message": "Resource not found."}), 404

    @app.errorhandler(405)
    def method_not_allowed(_error):
        return jsonify(error={"code": "METHOD_NOT_ALLOWED", "message": "Method not allowed."}), 405

    @app.errorhandler(500)
    def internal_error(_error):
        from .extensions import db
        db.session.rollback()
        return jsonify(error={"code": "INTERNAL_SERVER_ERROR", "message": "An unexpected error occurred."}), 500
