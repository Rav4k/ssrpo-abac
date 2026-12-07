from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST, require_safe

from .models import Role, StaffProfile, Status
from .policy import TRANSITIONS, visible_requests


def staff_profile(user):
    profile = StaffProfile.objects.filter(user=user).first()
    if profile is None:
        raise PermissionDenied("Для этой учётной записи не настроены права доступа.")
    return profile


@login_required
@never_cache
@require_safe
def board(request):
    profile = staff_profile(request.user)
    rows = [
        (job, TRANSITIONS.get((profile.role, job.status)))
        for job in visible_requests(profile).order_by("-id")
    ]
    return render(request, "municipal/board.html", {
        "profile": profile,
        "rows": rows,
        "status_scope": "Только выполненные" if profile.role == Role.REVIEWER else "Все статусы",
    })


@login_required
@require_POST
def change_status(request, pk):
    profile = staff_profile(request.user)
    scope = visible_requests(profile)
    job = get_object_or_404(scope, pk=pk)
    transition = TRANSITIONS.get((profile.role, job.status))
    target = request.POST.get("target")
    if transition is None or target != transition[0]:
        raise PermissionDenied("Этот переход недоступен для текущего статуса и роли.")

    # Compare against the previous status so a repeated or concurrent form cannot overwrite it.
    if not scope.filter(pk=pk, status=job.status).update(status=target):
        return HttpResponse("Статус уже изменился. Обновите список заявок.", status=409)
    messages.success(request, f"Заявка №{pk}. Новый статус — {Status(target).label.lower()}.")
    return redirect("board")
