from django.core.management.base import BaseCommand, CommandError

from municipal.models import District, WorkRequest, WorkType


class Command(BaseCommand):
    help = "Добавить городскую заявку со статусом «Создана»."

    def add_arguments(self, parser):
        parser.add_argument("title")
        parser.add_argument("--work-type", required=True, choices=WorkType.values)
        parser.add_argument("--district", required=True, choices=District.values)

    def handle(self, *args, **options):
        title = options["title"].strip()
        if not title or len(title) > WorkRequest._meta.get_field("title").max_length:
            raise CommandError("Название должно содержать от 1 до 160 символов.")
        job = WorkRequest.objects.create(
            title=title, work_type=options["work_type"], district=options["district"]
        )
        self.stdout.write(self.style.SUCCESS(f"Создана заявка №{job.pk}."))
