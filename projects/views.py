from http import HTTPStatus

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from core.services import paginate

from .forms import ProjectForm
from .models import Project
from .constants import STATUS_OPEN, STATUS_CLOSED


PAGE_SIZE = 12


def project_list(request):
    projects = Project.objects.select_related('owner').prefetch_related('participants').order_by('-created_at')
    page_obj = paginate(request, projects)
    return render(
        request,
        'projects/project_list.html',
        {'page_obj': page_obj, 'projects': projects}
    )


def project_detail(request, project_id):
    project = get_object_or_404(
        Project.objects.select_related('owner').prefetch_related('participants'),
        pk=project_id
    )
    return render(request, 'projects/project-details.html', {'project': project})


@login_required
def project_create(request):
    form = ProjectForm(request.POST or None)
    if form.is_valid():
        project = form.save(commit=False)
        project.owner = request.user
        project.save()
        project.participants.add(request.user)
        return redirect('projects:project_detail', project_id=project.pk)
    return render(request, 'projects/create-project.html', {'form': form, 'is_edit': False})


@login_required
def project_edit(request, project_id):
    project = get_object_or_404(Project, pk=project_id)
    if request.user != project.owner:
        return redirect('projects:project_detail', project_id=project_id)
    
    form = ProjectForm(request.POST or None, instance=project)
    if form.is_valid():
        form.save()
        return redirect('projects:project_detail', project_id=project.pk)
    
    return render(request, 'projects/create-project.html', {'form': form, 'is_edit': True})


@login_required
def favorite_projects(request):
    projects = request.user.favorites.select_related('owner').prefetch_related('participants').all()
    return render(request, 'projects/favorite_projects.html', {'projects': projects})


@login_required
@require_POST
def toggle_favorite(request, project_id):
    project = get_object_or_404(Project, pk=project_id)
    
    if is_favorited := request.user.favorites.filter(pk=project.pk).exists():
        request.user.favorites.remove(project)
    else:
        request.user.favorites.add(project)
        
    return JsonResponse({'status': 'ok', 'favorited': not is_favorited})


@login_required
@require_POST
def toggle_participate(request, project_id):
    project = get_object_or_404(Project, pk=project_id)
    
    if is_participant := project.participants.filter(pk=request.user.pk).exists():
        project.participants.remove(request.user)
    else:
        project.participants.add(request.user)
        
    return JsonResponse({'is_participant': not is_participant})


@login_required
@require_POST
def complete_project(request, project_id):
    project = get_object_or_404(Project, pk=project_id)
    if request.user == project.owner and project.status == STATUS_OPEN:
        project.status = STATUS_CLOSED
        project.save()
        return JsonResponse({'status': 'ok', 'project_status': STATUS_CLOSED})
    return JsonResponse({'status': 'error'}, status=HTTPStatus.BAD_REQUEST)
