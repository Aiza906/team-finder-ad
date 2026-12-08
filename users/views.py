from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from .forms import UserRegisterForm, UserLoginForm
from .models import User
from django.core.paginator import Paginator

def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('projects:project_list')
    else:
        form = UserRegisterForm()
    return render(request, 'users/register.html', {'form': form})

def user_login(request):
    if request.method == 'POST':
        form = UserLoginForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('projects:project_list')
    else:
        form = UserLoginForm()
    return render(request, 'users/login.html', {'form': form})

def user_logout(request):
    logout(request)
    return redirect('projects:project_list')

def user_detail(request, pk):
    user = get_object_or_404(User, pk=pk)
    projects = user.owned_projects.all()
    return render(request, 'users/user-details.html', {'user': user, 'projects': projects})

@login_required
def edit_profile(request):
    if request.method == 'POST':
        user = request.user
        user.name = request.POST.get('name', user.name)
        user.surname = request.POST.get('surname', user.surname)
        user.about = request.POST.get('about', user.about)
        user.phone = request.POST.get('phone', user.phone)
        user.github_url = request.POST.get('github_url', user.github_url)
        if 'avatar' in request.FILES:
            user.avatar = request.FILES['avatar']
        user.save()
        return redirect('user_detail', pk=user.pk)
    return render(request, 'users/edit_profile.html')

@login_required
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            return redirect('user_detail', pk=request.user.pk)
    else:
        form = PasswordChangeForm(request.user)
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

    paginator = Paginator(users, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'users/participants.html', {
        'participants': page_obj,
        'page_obj': page_obj,
        'active_filter': active_filter,
    })