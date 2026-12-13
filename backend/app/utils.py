from functools import wraps
from flask_login import current_user
from .errors import APIError
from .models import Role

def roles_required(*roles):
    allowed = {r.value if isinstance(r, Role) else r for r in roles}
    def decorator(fn):
        @wraps(fn)
        def wrapped(*args, **kwargs):
            if not current_user.is_authenticated:
                raise APIError(401, "UNAUTHORIZED", "Authentication required.")
            if current_user.role.value not in allowed:
                raise APIError(403, "FORBIDDEN", "You do not have permission to perform this operation.")
            return fn(*args, **kwargs)
        return wrapped
    return decorator

def json_body():
    from flask import request
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise APIError(400, "BAD_REQUEST", "Request body must be a JSON object.")
    return data
