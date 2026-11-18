"""Data access for the Friends page.

Everything the page reads from the database goes through
load_friends_page_data(). Today it returns sample data; once the User and
Friends_with models exist, rewrite only that function's body. Keep the same
keys (they're the schema's column names) and the view and template won't
need to change.
"""
from datetime import date

SAMPLE_ME = {
    "u_id": 4, "f_name": "Jamie", "l_name": "Rivera",
    "email": "jamie.rivera@example.com", "u_photo": None,
}

SAMPLE_FRIENDS = [
    {"u_id": 7, "f_name": "Chloe", "l_name": "Nguyen",
     "email": "chloe.nguyen@example.com", "u_photo": None,
     "bio": "Pho on rainy days, pastries on sunny ones.",
     "date_of_friendship": date(2025, 10, 15)},
    {"u_id": 9, "f_name": "Dev", "l_name": "Patel",
     "email": "dev.patel@example.com", "u_photo": None,
     "bio": "Hunting down the best biryani in Charlottesville.",
     "date_of_friendship": date(2025, 12, 5)},
    {"u_id": 12, "f_name": "Emma", "l_name": "Johnson",
     "email": "emma.johnson@example.com", "u_photo": None,
     "bio": "Brunch reviewer. Will drive 30 minutes for good hash browns, and "
            "another 30 if there's a patio. Currently ranking every eggs benedict "
            "on the Downtown Mall, one hollandaise at a time.",
     "date_of_friendship": date(2026, 1, 8)},
    {"u_id": 15, "f_name": "Frank", "l_name": "Li",
     "email": "frank.li@example.com", "u_photo": None,
     "bio": "",
     "date_of_friendship": date(2026, 3, 3)},
    {"u_id": 18, "f_name": "Grace", "l_name": "Okafor",
     "email": "grace.okafor@example.com", "u_photo": None,
     "bio": "Spice tolerance: high. Patience for slow service: low.",
     "date_of_friendship": date(2026, 6, 21)},
    {"u_id": 22, "f_name": "Henry", "l_name": "Alvarez",
     "email": "henry.alvarez@example.com", "u_photo": None,
     "bio": "Taco Tuesday is a lifestyle.",
     "date_of_friendship": date(2026, 9, 30)},
]


def load_friends_page_data(user):
    """Return (me, friends) for the given logged-in user.

    me:      one User row  -> u_id, f_name, l_name, email, u_photo
    friends: list of User rows for that user's friends, each also carrying
             date_of_friendship from Friends_with -> u_id, f_name, l_name,
             email, u_photo, bio, date_of_friendship

    TODO: replace with real queries once the models exist. `user` is
    ignored for now.
    """
    # Copies, so callers can't accidentally modify the sample data.
    return dict(SAMPLE_ME), [dict(f) for f in SAMPLE_FRIENDS]
