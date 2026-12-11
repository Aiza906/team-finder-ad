from django.contrib import admin

from .models import Project


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    # Какие поля показывать в списке объектов
    list_display = ('name', 'owner', 'status', 'created_at')

    # По каким полям можно искать (появится строка поиска)
    search_fields = ('name', 'description', 'owner__email')

    # Фильтры справа (по статусу и дате)
    list_filter = ('status', 'created_at')

    # Сортировка по умолчанию (новые сверху)
    ordering = ('-created_at',)
