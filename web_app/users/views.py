from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from .forms import UserRegisterForm, ProfileForm, UserRoleForm
from django.contrib import messages
from .models import User
from .decorators import require_roles
from .forms import AddressForm
from .models import Address
from django.views.decorators.http import require_POST
from django.contrib.auth.views import PasswordChangeView
from django.urls import reverse_lazy


class UserPasswordChangeView(PasswordChangeView):
    template_name = 'users/password_change_form.html'
    success_url = reverse_lazy('users:password_change_done')

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        # Apply bootstrap classes to password fields
        for fname in ['old_password', 'new_password1', 'new_password2']:
            if fname in form.fields:
                form.fields[fname].widget.attrs.setdefault('class', 'form-control')
        return form


@require_roles('admin')
@login_required
def users_list(request):
    users = User.objects.all()
    return render(request, 'users/list.html', {'users': users})

@require_roles('admin')
@login_required
def edit_user_role(request, user_id):
    user = get_object_or_404(User, pk=user_id)
    if request.method == 'POST':
        form = UserRoleForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, f'User {user.username} role updated to {user.get_role_display()}.')
            return redirect('users:list')
    else:
        form = UserRoleForm(instance=user)
    return render(request, 'users/role_edit.html', {'form': form, 'user_obj': user})

def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, f"Welcome, {user.username}!")
            # Redirect admin/staff to dashboard
            if getattr(user, 'role', '') in ('admin', 'staff') or user.is_superuser:
                return redirect('dashboard:index')
            return redirect('medicines:list')
        messages.error(request, 'Invalid credentials')
    return render(request, 'users/login.html')

def user_logout(request):
    logout(request)
    return redirect('users:login')

def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created. Welcome!')
            return redirect('medicines:list')
    else:
        form = UserRegisterForm()
    return render(request, 'users/register.html', {'form': form})

@login_required
def profile(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated')
            return redirect('users:profile')
    else:
        form = ProfileForm(instance=request.user)
    return render(request, 'users/profile.html', {'form': form})


@login_required
def quick_update_address(request):
    """Quick endpoint to update the user's address/phone from the avatar modal.
    Accepts POST with 'address' and 'phone' and updates the user profile.
    Redirects back to the same page (or to dashboard) with a message.
    """
    if request.method == 'POST':
        address = request.POST.get('address', '')
        phone = request.POST.get('phone', '')
        # optional: allow updating first/last/email if provided
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        u = request.user
        u.address = address
        u.phone = phone
        if first_name is not None:
            u.first_name = first_name
        if last_name is not None:
            u.last_name = last_name
        if email is not None:
            u.email = email
        u.save()
        messages.success(request, 'Address updated')
        # also persist the cart if present
        try:
            u.cart = request.session.get('cart', {}) or {}
            u.save(update_fields=['cart'])
        except Exception:
            pass
    # redirect back to the referring page if possible
    ref = request.META.get('HTTP_REFERER') or '/' 
    return redirect(ref)


@login_required
def addresses(request):
    """List saved addresses; if none redirect to add form."""
    qs = Address.objects.filter(user=request.user)
    if not qs.exists():
        return redirect('users:address_add')
    return render(request, 'users/addresses.html', {'addresses': qs})


@login_required
def address_add(request):
    if request.method == 'POST':
        form = AddressForm(request.POST)
        if form.is_valid():
            addr = form.save(commit=False)
            addr.user = request.user
            # if setting default, clear others
            if addr.is_default:
                Address.objects.filter(user=request.user, is_default=True).update(is_default=False)
            addr.save()
            messages.success(request, 'Address saved')
            return redirect('users:addresses')
    else:
        form = AddressForm()
    return render(request, 'users/address_form.html', {'form': form})


@login_required
@require_POST
def address_delete(request, pk):
    """Delete an address owned by the requesting user. Only accepts POST."""
    addr = get_object_or_404(Address, pk=pk, user=request.user)
    addr.delete()
    messages.success(request, 'Address deleted')
    return redirect('users:addresses')

def forbidden(request):
    return render(request, 'users/forbidden.html')
