from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError, OperationalError, connection
from django.http import JsonResponse,Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from . import data
from .models import Moderation, User


@login_required
def my_profile(request):
    profile_data = data.load_profile_page_data(request.user)
    profile_data["cuisine_options"] = data.cuisine_options(request.user)
    return render(request, "users/myprofile.html", {
        "profile_data": profile_data,
    })

@login_required
def user_profile(request, u_id):
    if u_id == request.user.pk:
        return redirect("myprofile")

    profile_user = get_object_or_404(User, pk=u_id)
    if profile_user.is_banned and not request.user.is_mod:
        raise Http404  # hide banned accounts from regular users

    profile_data = data.load_profile_page_data(profile_user)
    profile_data["user"].pop("email", None)   # don't expose other users' emails

    return render(request, "users/user_profile.html", {
        "profile_user": profile_user,
        "profile_data": profile_data,
    })


def _error(message, status=400):
    return JsonResponse({"error": message}, status=status)


@login_required
@require_POST
def edit_profile(request):
    f_name = request.POST.get("f_name", "").strip()
    l_name = request.POST.get("l_name", "").strip()
    u_photo = request.POST.get("u_photo", "").strip()
    bio = request.POST.get("bio", "").strip()

    if not f_name or not l_name:
        return _error("First and last name are required.")
    if len(f_name) > 100 or len(l_name) > 100:
        return _error("Names must be 100 characters or fewer.")
    if len(u_photo) > 500:
        return _error("Photo URL must be 500 characters or fewer.")

    return JsonResponse({"user": data.update_profile(request.user, f_name, l_name, u_photo, bio)})


@login_required
@require_POST
def edit_preferences(request):
    """Save the signed-in user's favorite cuisines from the Edit profile dialog."""
    chosen = {c.strip() for c in request.POST.getlist("cuisine") if c.strip()}
    if not chosen <= set(data.cuisine_options(request.user)):
        return _error("Please choose cuisines from the list.")
    return JsonResponse({"preferences": data.update_preferences(request.user, chosen)})


@login_required
@require_POST
def edit_review(request, r_id):
    try:
        rating = int(request.POST.get("rating", ""))
    except ValueError:
        return _error("Rating must be a number.")
    if not 1 <= rating <= 5:
        return _error("Rating must be between 1 and 5.")
    if request.user.is_banned:
        return _error("Your account is banned, so you can't edit reviews.", status=403)
    comment = request.POST.get("comment", "").strip()

    review = data.update_review(request.user, r_id, rating, comment)
    if review is None:
        return _error("Review not found.", status=404)
    return JsonResponse({"review": review})


@login_required
@require_POST
def remove_review(request, r_id):
    if not data.delete_review(request.user, r_id):
        return _error("Review not found.", status=404)
    return JsonResponse({"ok": True})


# Two layers of protection
# App level: @moderator_required blocks anyone whose is_mod is false
# (HTTP 403) & moderators can't ban other moderators
# Database level: banning goes through the stored procedure sp_ban_user,
# whose INSERT into `moderates` fires trg_moderates_before_insert
# (no self-bans & only a mod can ban not user) and trg_moderates_after_insert
# which sets user.is_banned to true. If you unban it deletes the `moderates` 
# row, which runs trg_moderates_after_delete which clears user.is_banned.

def moderator_required(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_mod:
            raise PermissionDenied("Moderators only.")
        return view(request, *args, **kwargs)
    return wrapper


def _back(request):
    """Return to the page the button was on (if it's on this site), else the moderation page."""
    next_url = request.POST.get("next", "")
    if next_url and url_has_allowed_host_and_scheme(
        next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        return redirect(next_url)
    return redirect("moderation")


@login_required
@moderator_required
def moderation(request):
    bans = (Moderation.objects
            .select_related("banned_user", "moderator")
            .order_by("banned_user__first_name", "banned_user__last_name"))
    users = (User.objects
             .filter(is_mod=False)
             .order_by("is_banned", "first_name", "last_name"))
    return render(request, "users/moderation.html", {"bans": bans, "users": users})


@login_required
@moderator_required
@require_POST
def ban_user(request, u_id):
    target = get_object_or_404(User, pk=u_id)
    name = target.get_full_name() or target.email

    if target.is_mod:
        messages.error(request, "Moderators can't be banned.")
        return _back(request)

    try:
        with connection.cursor() as cursor:
            cursor.callproc("sp_ban_user", [request.user.pk, target.pk])
    except OperationalError as exc:
        # A trigger refused the ban (SIGNAL SQLSTATE '45000' = MySQL error 1644).
        if exc.args and exc.args[0] == 1644:
            messages.error(request, exc.args[1])
            return _back(request)
        raise
    except IntegrityError:
        # moderates.banned_id is the primary key: this user is already banned.
        messages.info(request, f"{name} is already banned.")
        return _back(request)

    messages.success(request, f"{name} has been banned.")
    return _back(request)


@login_required
@moderator_required
@require_POST
def unban_user(request, u_id):
    target = get_object_or_404(User, pk=u_id)
    name = target.get_full_name() or target.email

    deleted, _ = Moderation.objects.filter(banned_user=target).delete()
    if deleted:
        messages.success(request, f"{name} has been unbanned.")
    else:
        messages.info(request, f"{name} wasn't banned.")
    return _back(request)
