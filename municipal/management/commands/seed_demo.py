from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from municipal.models import District, Role, StaffProfile, Status, WorkRequest, WorkType


DEMO_PASSWORD = "Study-ABAC-47"
DEMO_USERS = [
    ("head", Role.HEAD, WorkType.ROADS, ""),
    ("worker", Role.WORKER, WorkType.ROADS, District.NORTH),
    ("reviewer", Role.REVIEWER, "", District.NORTH),
]
DEMO_REQUESTS = [
    ("Заменить урну у сквера «Северный»", WorkType.PARKS, District.NORTH, Status.DONE),
    ("Убрать ветки у городской библиотеки", WorkType.PARKS, District.NORTH, Status.CREATED),
    ("Обновить разметку у вокзала", WorkType.ROADS, District.CENTRAL, Status.DONE),
    ("Восстановить покрытие на Парковой улице", WorkType.ROADS, District.NORTH, Status.CONFIRMED),
    ("Отремонтировать пешеходный переход у школы", WorkType.ROADS, District.NORTH, Status.DONE),
    ("Установить знак на Садовой улице", WorkType.ROADS, District.NORTH, Status.IN_PROGRESS),
    ("Устранить выбоину на улице Мира", WorkType.ROADS, District.NORTH, Status.CREATED),
]


class Command(BaseCommand):
    help = "Создать демонстрационные учётные записи и заявки."

    @transaction.atomic
    def handle(self, *args, **options):
        users = get_user_model().objects
        for username, role, work_type, district in DEMO_USERS:
            user, created = users.get_or_create(username=username)
            if created:
                user.set_password(DEMO_PASSWORD)
                user.save(update_fields=["password"])
                StaffProfile.objects.create(
                    user=user, role=role, work_type=work_type, district=district
                )
        for title, work_type, district, status in DEMO_REQUESTS:
            WorkRequest.objects.get_or_create(
                title=title, work_type=work_type, district=district, defaults={"status": status}
            )
        self.stdout.write(self.style.SUCCESS("Демонстрационные данные готовы."))
