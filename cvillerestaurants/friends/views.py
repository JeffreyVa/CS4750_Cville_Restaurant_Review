from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .data import load_friends_page_data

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
