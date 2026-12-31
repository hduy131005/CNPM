from functools import wraps
from flask import abort
from flask_login import current_user
from models import UserRole

def role_required(*roles):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            if not current_user.is_authenticated:
                abort(401)
            if current_user.user_role == UserRole.ADMIN:
                if "ADMIN" in roles:
                    return func(*args, **kwargs)
            elif current_user.user_role == UserRole.USER:
                if current_user.staffs:
                    staff = current_user.staffs[0]
                    if staff.role:
                        role_name = staff.role.name.upper()
                        if role_name in roles:
                            return func(*args, **kwargs)
            abort(403)
        return wrapper
    return decorator