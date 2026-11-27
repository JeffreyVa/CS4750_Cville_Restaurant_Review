from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils.text import slugify

from .data import load_cuisines_page_data

# Same tones as cville-eats.css (.tone-*), used as a placeholder when a
# restaurant has no photo.
TONES = ["clay", "terracotta", "sage", "amber", "marigold", "plum"]


def _me_for_display(me):
    return {
        **me,
        "name": f"{me['f_name']} {me['l_name']}",
        "initials": ((me["f_name"] or "")[:1] + (me["l_name"] or "")[:1]).upper(),
        "tone": TONES[me["u_id"] % len(TONES)],
    }


def _restaurant_for_display(row):
    """Add the display-only fields the template needs."""
    avg = row["avg_rating"]
    filled = round(avg) if avg is not None else 0
    return {
        **row,
        "stars": "★" * filled + "☆" * (5 - filled),
        "tone": TONES[row["r_id"] % len(TONES)],  # stable per restaurant
    }


def _group_by_cuisine(rows):
    """Turn flat (cuisine, restaurant) rows into a list of cuisines, each with
    its restaurants. Cuisines are A–Z; restaurants are highest rated first,
    with unreviewed ones last."""
    groups = {}
    for row in rows:
        groups.setdefault(row["cuisine"], []).append(_restaurant_for_display(row))

    cuisines = []
    for name in sorted(groups, key=str.lower):
        restaurants = sorted(
            groups[name],
            key=lambda r: (r["avg_rating"] is None, -(r["avg_rating"] or 0),
                           r["r_name"].lower()),
        )
        cuisines.append({
            "name": name,
            "slug": slugify(name),  # anchor id for the jump links
            "restaurants": restaurants,
        })
    return cuisines


@login_required
def cuisines_list(request):
    me, rows = load_cuisines_page_data(request.user)
    cuisines = _group_by_cuisine(rows)
    return render(request, "cuisines/cuisines.html", {
        "me": _me_for_display(me),
        "cuisines": cuisines,
        "restaurant_total": len({r["r_id"] for r in rows}),
    })
