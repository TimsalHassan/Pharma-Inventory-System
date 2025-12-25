from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import User
from .forms import UserRoleForm
from .decorators import require_roles
from django.contrib import messages

@require_roles('admin')
@login_required
def edit_user_role(request, user_id):
    user = get_object_or_404(User, pk=user_id)
    if request.method == 'POST':
        form = UserRoleForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, 'User role updated.')
            return redirect('users:list')
    else:
        form = UserRoleForm(instance=user)
    return render(request, 'users/role_edit.html', {'form': form, 'user_obj': user})
