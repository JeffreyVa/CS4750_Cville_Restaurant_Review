from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import transaction
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .data import load_friends_page_data
from .models import FriendRequest, FriendsWith

# Same avatar tones as cville-eats.css (.tone-*) and myprofile.html.
TONES = ["clay", "terracotta", "sage", "amber", "marigold", "plum"]

SORT_OPTIONS = [
    ("recent", "Newest friends"),
    ("oldest", "Oldest friends"),
    ("name", "Name (A–Z)"),
]


def _initials(person):
    return ((person["f_name"] or "")[:1] + (person["l_name"] or "")[:1]).upper()


def _for_display(person):
    """Add the display-only fields the template needs."""
    return {
        **person,
        "name": f"{person['f_name']} {person['l_name']}",
        "initials": _initials(person),
        "tone": TONES[person["u_id"] % len(TONES)],  # stable per user
    }


@login_required
def friends_list(request):
    query = request.GET.get("q", "").strip()
    sort = request.GET.get("sort", "recent")

    me, friends = load_friends_page_data(request.user)
    total = len(friends)

    friends = [_for_display(f) for f in friends]
    if query:
        friends = [f for f in friends if query.lower() in f["name"].lower()]

    if sort == "oldest":
        friends.sort(key=lambda f: f["date_of_friendship"])
    elif sort == "name":
        friends.sort(key=lambda f: f["name"].lower())
    else:
        sort = "recent"
        friends.sort(key=lambda f: f["date_of_friendship"], reverse=True)

    return render(request, "friends/friends.html", {
        "me": _for_display(me),
        "friends": friends,
        "total": total,
        "query": query,
        "sort": sort,
        "sort_options": SORT_OPTIONS,
    })


def _error(message, status=400):
    return JsonResponse({"error": message}, status=status)


@login_required
@require_POST
def add_friend(request):
    email = request.POST.get("email", "").strip()
    if not email or len(email) > 254:
        return _error("Enter a valid email address.")
    try:
        validate_email(email)
    except ValidationError:
        return _error("Enter a valid email address.")

    user_model = get_user_model()
    try:
        friend = user_model.objects.get(email__iexact=email)
    except user_model.DoesNotExist:
        return _error("No account was found with that email.", status=404)

    if friend.pk == request.user.pk:
        return _error("You cannot send a friend request to yourself.")

    with transaction.atomic():
        # Serialize requests for this pair so opposite-direction requests
        # cannot both remain pending.
        list(
            user_model.objects.select_for_update()
            .filter(pk__in=(request.user.pk, friend.pk))
            .order_by("pk")
            .values_list("pk", flat=True)
        )

        already_friends = FriendsWith.objects.filter(
            Q(user_1=request.user, user_2=friend)
            | Q(user_1=friend, user_2=request.user)
        ).exists()
        if already_friends:
            return _error("You're already friends.", status=409)

        incoming_request = (
            FriendRequest.objects.select_for_update()
            .filter(sender=friend, recipient=request.user)
            .first()
        )
        if incoming_request:
            first_user, second_user = sorted(
                (request.user, friend),
                key=lambda item: item.pk,
            )
            friendship, _ = FriendsWith.objects.get_or_create(
                user_1=first_user,
                user_2=second_user,
                defaults={"date_of_friendship": timezone.localdate()},
            )
            FriendRequest.objects.filter(
                Q(sender=request.user, recipient=friend)
                | Q(sender=friend, recipient=request.user)
            ).delete()
            return JsonResponse({
                "status": "friends",
                "message": "You're now friends.",
                "friend": _for_display({
                    "u_id": friend.pk,
                    "f_name": friend.first_name,
                    "l_name": friend.last_name,
                    "email": friend.email,
                    "u_photo": friend.u_photo,
                    "bio": friend.bio,
                    "date_of_friendship": friendship.date_of_friendship,
                }),
            })

        request_already_sent = FriendRequest.objects.filter(
            sender=request.user,
            recipient=friend,
        ).exists()
        if request_already_sent:
            return _error("Friend request already sent.", status=409)

        FriendRequest.objects.create(
            sender=request.user,
            recipient=friend,
        )

    return JsonResponse({
        "status": "pending",
        "message": "Friend request sent.",
    }, status=201)


@login_required
@require_POST
def remove_friend(request):
    try:
        friend_id = int(request.POST.get("friend_id", ""))
    except ValueError:
        return _error("Friend ID must be a number.")

    if friend_id == request.user.pk:
        return _error("You cannot remove yourself.")

    with transaction.atomic():
        deleted, _ = FriendsWith.objects.filter(
            Q(user_1=request.user, user_2_id=friend_id)
            | Q(user_1_id=friend_id, user_2=request.user)
        ).delete()

    if not deleted:
        return _error("Friendship not found.", status=404)

    return JsonResponse({"ok": True})
