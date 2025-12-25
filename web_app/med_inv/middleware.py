from django.shortcuts import redirect, render

class RoleRequiredMiddleware:
    """Middleware to check view attribute `required_roles` (if present) and ensure request.user.role is allowed.
    Views may set `required_roles = ['admin']` on the view function.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)

    def process_view(self, request, view_func, view_args, view_kwargs):
        required = getattr(view_func, 'required_roles', None)
        if required:
            user = request.user
            if not user.is_authenticated:
                return redirect('users:login')
            # allow superuser
            if user.is_superuser or user.role in required:
                return None
            # Render the forbidden template in-place with 403 so the user stays on the same URL
            return render(request, 'users/forbidden.html', status=403)
        return None
