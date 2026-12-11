from django.core.paginator import Paginator


def paginate(request, queryset, page_size=12):
    """
    Возвращает объект страницы (Page) для переданного queryset.
    """
    paginator = Paginator(queryset, page_size)
    page_number = request.GET.get('page')
    return paginator.get_page(page_number)
