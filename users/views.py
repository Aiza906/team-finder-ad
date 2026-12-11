from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.shortcuts import get_object_or_404, redirect, render

from core.services import paginate

from .constants import PAGE_SIZE
from .forms import UserEditForm, UserLoginForm, UserRegisterForm
from .models import User


def register(request):
    form = UserRegisterForm(request.POST or None)
    if form.is_valid():
        user = form.save()
        login(request, user)
        return redirect('projects:project_list')
    return render(request, 'users/register.html', {'form': form})


def user_login(request):
    form = UserLoginForm(data=request.POST or None)
    if form.is_valid():
        user = form.get_user()
        login(request, user)
        return redirect('projects:project_list')
    return render(request, 'users/login.html', {'form': form})


def user_logout(request):
    logout(request)
    return redirect('projects:project_list')


def user_detail(request, user_id):
    user = get_object_or_404(User, pk=user_id)
    projects = user.owned_projects.all()
    return render(request, 'users/user-details.html', {'user': user, 'projects': projects})


@login_required
def edit_profile(request):
    form = UserEditForm(
        request.POST or None,
        request.FILES or None,
        instance=request.user
    )
    if form.is_valid():
        form.save()
        return redirect('users:user_detail', user_id=request.user.pk)
    return render(request, 'users/edit_profile.html', {'form': form})


@login_required
def change_password(request):
    form = PasswordChangeForm(request.user, request.POST or None)
    if form.is_valid():
        user = form.save()
        update_session_auth_hash(request, user)
        return redirect('users:user_detail', user_id=request.user.pk)
    return render(request, 'users/change_password.html', {'form': form})


def user_list(request):
    users = User.objects.all().order_by('-id')
    active_filter = request.GET.get('filter', '')

    if request.user.is_authenticated and active_filter:
        if active_filter == 'owners-of-favorite-projects':
            favorite_projects = request.user.favorites.all()
            users = User.objects.filter(owned_projects__in=favorite_projects).distinct()

        elif active_filter == 'owners-of-participating-projects':
            my_projects = request.user.participating_projects.all()
            users = User.objects.filter(owned_projects__in=my_projects).distinct()

        elif active_filter == 'interested-in-my-projects':
            my_projects = request.user.owned_projects.all()
            users = User.objects.filter(favorites__in=my_projects).distinct()

        elif active_filter == 'participants-of-my-projects':
            my_projects = request.user.owned_projects.all()
            users = User.objects.filter(participating_projects__in=my_projects).distinct()

    page_obj = paginate(request, users, page_size=PAGE_SIZE)

    return render(request, 'users/participants.html', {
        'participants': page_obj,
        'page_obj': page_obj,
        'active_filter': active_filter,
    })
