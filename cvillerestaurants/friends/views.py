from datetime import date

from django.shortcuts import render

# ---------------------------------------------------------------------------
# SAMPLE DATA, for designing the page. Field names match the schema
# (User + Friends_with) so the template won't change when real data arrives.
# Replace these with database queries once the models exist.
# ---------------------------------------------------------------------------
SAMPLE_ME = {"u_id": 4, "f_name": "Jamie", "l_name": "Rivera", "u_photo": None}

SAMPLE_FRIENDS = [
    {"u_id": 7, "f_name": "Chloe", "l_name": "Nguyen", "u_photo": None,
     "bio": "Pho on rainy days, pastries on sunny ones.",
     "date_of_friendship": date(2025, 10, 15)},
    {"u_id": 9, "f_name": "Dev", "l_name": "Patel", "u_photo": None,
     "bio": "Hunting down the best biryani in Charlottesville.",
     "date_of_friendship": date(2025, 12, 5)},
    {"u_id": 12, "f_name": "Emma", "l_name": "Johnson", "u_photo": None,
     "bio": "Brunch reviewer. Will drive 30 minutes for good hash browns, and "
            "another 30 if there's a patio. Currently ranking every eggs benedict "
            "on the Downtown Mall, one hollandaise at a time.",
     "date_of_friendship": date(2026, 1, 8)},
    {"u_id": 15, "f_name": "Frank", "l_name": "Li", "u_photo": None,
     "bio": "",
     "date_of_friendship": date(2026, 3, 3)},
    {"u_id": 18, "f_name": "Grace", "l_name": "Okafor", "u_photo": None,
     "bio": "Spice tolerance: high. Patience for slow service: low.",
     "date_of_friendship": date(2026, 6, 21)},
    {"u_id": 22, "f_name": "Henry", "l_name": "Alvarez", "u_photo": None,
     "bio": "Taco Tuesday is a lifestyle.",
     "date_of_friendship": date(2026, 9, 30)},
]

# Same avatar tones as cville-eats.css (.tone-*) and myprofile.html.
TONES = ["clay", "terracotta", "sage", "amber", "marigold", "plum"]

SORT_OPTIONS = [
    ("recent", "Newest friends"),
    ("oldest", "Oldest friends"),
    ("name", "Name (A–Z)"),
]


def _initials(person):
    return ((person["f_name"] or "")[:1] + (person["l_name"] or "")[:1]).upper()


def friends_list(request):
    query = request.GET.get("q", "").strip()
    sort = request.GET.get("sort", "recent")

    friends = [
        {
            **f,
            "name": f"{f['f_name']} {f['l_name']}",
            "initials": _initials(f),
            "tone": TONES[f["u_id"] % len(TONES)],  # stable per user
        }
        for f in SAMPLE_FRIENDS
    ]
    if query:
        friends = [f for f in friends if query.lower() in f["name"].lower()]

    if sort == "oldest":
        friends.sort(key=lambda f: f["date_of_friendship"])
    elif sort == "name":
        friends.sort(key=lambda f: f["name"].lower())
    else:
        sort = "recent"
        friends.sort(key=lambda f: f["date_of_friendship"], reverse=True)

    me = {**SAMPLE_ME, "initials": _initials(SAMPLE_ME),
          "tone": TONES[SAMPLE_ME["u_id"] % len(TONES)]}

    return render(request, "friends/friends.html", {
        "me": me,
        "friends": friends,
        "total": len(SAMPLE_FRIENDS),
        "query": query,
        "sort": sort,
        "sort_options": SORT_OPTIONS,
    })
