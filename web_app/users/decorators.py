from functools import wraps

def require_roles(*roles):
    """Decorator to mark a view with required roles for RoleRequiredMiddleware.

    Usage:
        @require_roles('admin')
        def my_view(request):
            ...

    The middleware checks view_func.required_roles and enforces access.
    """
    def decorator(view_func):
            @wraps(view_func)
            def _wrapped(*args, **kwargs):
                return view_func(*args, **kwargs)

            # Attach required_roles attribute on both original and wrapper to be safe
            setattr(view_func, 'required_roles', roles)
            setattr(_wrapped, 'required_roles', roles)
            return _wrapped

    return decorator
