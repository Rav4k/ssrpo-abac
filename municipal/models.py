from django.conf import settings
from django.db import models


class Role(models.TextChoices):
    HEAD = "head", "Руководитель отдела"
    WORKER = "worker", "Исполнитель"
    REVIEWER = "reviewer", "Проверяющий"


class WorkType(models.TextChoices):
    ROADS = "roads", "Дорожные работы"
    PARKS = "parks", "Благоустройство"


class District(models.TextChoices):
    NORTH = "north", "Северный"
    CENTRAL = "central", "Центральный"


class Status(models.TextChoices):
    CREATED = "created", "Создана"
    IN_PROGRESS = "in_progress", "В работе"
    DONE = "done", "Выполнена"
    CONFIRMED = "confirmed", "Подтверждена"


class StaffProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    role = models.CharField(max_length=8, choices=Role.choices)
    work_type = models.CharField(max_length=8, choices=WorkType.choices, blank=True)
    district = models.CharField(max_length=8, choices=District.choices, blank=True)


class WorkRequest(models.Model):
    title = models.CharField(max_length=160)
    work_type = models.CharField(max_length=8, choices=WorkType.choices)
    district = models.CharField(max_length=8, choices=District.choices)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.CREATED)
