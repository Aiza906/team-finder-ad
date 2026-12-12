from io import BytesIO
import random

from django.contrib.auth.models import AbstractUser
from django.core.files.base import ContentFile
from django.db import models
from django.urls import reverse
from PIL import Image, ImageDraw, ImageFont

from .constants import (
    USER_ABOUT_MAX_LENGTH,
    USER_NAME_MAX_LENGTH,
    USER_PHONE_MAX_LENGTH,
    USER_SURNAME_MAX_LENGTH,
    AVATAR_SIZE,
    AVATAR_TEXT_COLOR,
    AVATAR_FONT_NAME,
    AvatarColor,
)
from .managers import UserManager


class User(AbstractUser):
    username = None
    email = models.EmailField(unique=True, verbose_name='Email')
    name = models.CharField(
        max_length=USER_NAME_MAX_LENGTH,
        verbose_name='Имя'
    )
    surname = models.CharField(
        max_length=USER_SURNAME_MAX_LENGTH,
        verbose_name='Фамилия'
    )
    avatar = models.ImageField(
        upload_to='avatars/',
        blank=True,
        null=True,
        verbose_name='Аватар'
    )
    phone = models.CharField(
        max_length=USER_PHONE_MAX_LENGTH,
        blank=True,
        verbose_name='Телефон'
    )
    github_url = models.URLField(blank=True, verbose_name='Ссылка на GitHub')
    about = models.TextField(
        max_length=USER_ABOUT_MAX_LENGTH,
        blank=True,
        verbose_name='О себе'
    )
    favorites = models.ManyToManyField(
        'projects.Project',
        related_name='interested_users',
        blank=True,
        verbose_name='Избранные проекты'
    )
    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['name', 'surname']

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        return f"{self.name} {self.surname}"

    def get_absolute_url(self):
        return reverse('users:user_detail', args=[str(self.pk)])

    def save(self, *args, **kwargs):
        if not self.avatar and self.name:
            self.avatar = self.generate_avatar()
        super().save(*args, **kwargs)

    def generate_avatar(self):
        # Создаём однотонную картинку с первой буквой имени
        letter = self.name[0].upper()
        # Берём случайный цвет из enum
        bg_color = random.choice(list(AvatarColor)).value

        image = Image.new('RGB', (AVATAR_SIZE, AVATAR_SIZE), bg_color)
        draw = ImageDraw.Draw(image)

        font_size = AVATAR_SIZE // 2

        try:
            font = ImageFont.truetype(AVATAR_FONT_NAME, font_size)
        except IOError:
            try:
                font = ImageFont.load_default(size=font_size)
            except TypeError:
                font = ImageFont.load_default()

        bbox = draw.textbbox((0, 0), letter, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        position = (
            (AVATAR_SIZE - text_width) / 2,
            (AVATAR_SIZE - text_height) / 2 - (AVATAR_SIZE * 0.05)
        )
        draw.text(position, letter, fill=AVATAR_TEXT_COLOR, font=font)

        buffer = BytesIO()
        image.save(buffer, format='PNG')
        return ContentFile(buffer.getvalue(), name=f'{self.email}_avatar.png')
    