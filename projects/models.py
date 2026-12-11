from django.conf import settings
from django.db import models
from django.urls import reverse

from .constants import (
    PROJECT_NAME_MAX_LENGTH,
    STATUS_CHOICES,
    STATUS_OPEN,
)


class Project(models.Model):
    name = models.CharField(
        max_length=PROJECT_NAME_MAX_LENGTH,
        verbose_name='Название'
    )
    description = models.TextField(
        blank=True,
        verbose_name='Описание'
    )
    github_url = models.URLField(
        blank=True,
        verbose_name='Ссылка на GitHub'
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='owned_projects',
        verbose_name='Автор'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )
    status = models.CharField(
        max_length=max(len(choice[0]) for choice in STATUS_CHOICES),
        choices=STATUS_CHOICES,
        default=STATUS_OPEN,
        verbose_name='Статус'
    )
    participants = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name='participating_projects',
        blank=True,
        verbose_name='Участники'
    )

    
    class Meta:
        verbose_name = 'Проект'
        verbose_name_plural = 'Проекты'


    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('projects:project_detail', args=[str(self.pk)])
    