from .models import Role, Status, WorkRequest


TRANSITIONS = {
    (Role.WORKER, Status.CREATED): (Status.IN_PROGRESS, "Взять в работу"),
    (Role.WORKER, Status.IN_PROGRESS): (Status.DONE, "Отметить выполненной"),
    (Role.REVIEWER, Status.DONE): (Status.CONFIRMED, "Подтвердить"),
}


def visible_requests(profile):
    requests = WorkRequest.objects.all()
    if profile.role == Role.HEAD and profile.work_type:
        return requests.filter(work_type=profile.work_type)
    if profile.role == Role.WORKER and profile.work_type and profile.district:
        return requests.filter(work_type=profile.work_type, district=profile.district)
    if profile.role == Role.REVIEWER and profile.district:
        return requests.filter(district=profile.district, status=Status.DONE)
    return requests.none()
