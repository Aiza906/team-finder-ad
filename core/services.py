from django.core.paginator import Paginator

from .constants import PAGE_SIZE


def paginate(request, queryset, page_size=PAGE_SIZE):
    paginator = Paginator(queryset, page_size)
    page_number = request.GET.get('page')
    return paginator.get_page(page_number)


def get_projects_with_related():
    """
    Возвращает queryset проектов с предзагруженными автором и участниками.
    """
    from projects.models import Project
    return Project.objects.select_related('owner').prefetch_related('participants')
