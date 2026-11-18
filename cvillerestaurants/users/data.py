"""Data access for the My Profile page.

Everything the page reads from the database goes through
load_profile_page_data(). Today it returns sample data; once the User,
Preferences, Friends_with and Review models exist, rewrite only that
function's body. Keep the same keys (they're the schema's column names) and
the view and template won't need to change.
"""
from datetime import date

SAMPLE_USER = {
    "u_id": 4, "f_name": "Jamie", "l_name": "Rivera",
    "email": "jamie.rivera@example.com", "u_photo": None,
    "is_mod": False, "is_banned": False,
    "bio": "Taco truck loyalist and brunch enthusiast. Always looking for the "
           "next great patio.",
}

SAMPLE_PREFERENCES = ["Mexican", "Italian", "Vegetarian", "Japanese"]

SAMPLE_FRIENDS = [
    {"f_name": "Chloe", "l_name": "Nguyen", "u_photo": None,
     "date_of_friendship": date(2025, 10, 15)},
    {"f_name": "Dev", "l_name": "Patel", "u_photo": None,
     "date_of_friendship": date(2025, 12, 5)},
    {"f_name": "Emma", "l_name": "Johnson", "u_photo": None,
     "date_of_friendship": date(2026, 1, 8)},
    {"f_name": "Frank", "l_name": "Li", "u_photo": None,
     "date_of_friendship": date(2026, 3, 3)},
]

SAMPLE_REVIEWS = [
    {"r_id": 1, "r_name": "The Alley Light", "price_range": "$$$", "r_photo": None,
     "rating": 5,
     "comment": "Cozy spot with a creative menu. The roasted carrots were the "
                "star of the night.",
     "date": date(2026, 10, 21)},
    {"r_id": 2, "r_name": "Mas Tapas", "price_range": "$$", "r_photo": None,
     "rating": 4,
     "comment": "Great small plates for sharing. Gets loud on weekends, so go early.",
     "date": date(2026, 9, 28)},
    {"r_id": 3, "r_name": "Ivy Provisions", "price_range": "$", "r_photo": None,
     "rating": 5,
     "comment": "Best sandwiches around, and the coffee is excellent too.",
     "date": date(2026, 9, 2)},
    {"r_id": 4, "r_name": "Taco Fiesta", "price_range": "$", "r_photo": None,
     "rating": 3,
     "comment": "Tasty and cheap, but the tortillas were a little dry this time.",
     "date": date(2026, 7, 14)},
    {"r_id": 5, "r_name": "Sakura Sushi House", "price_range": "$$$", "r_photo": None,
     "rating": 4,
     "comment": "Very fresh fish. Pricey, though worth it for a special occasion.",
     "date": date(2026, 5, 30)},
]


def load_profile_page_data(user):
    """Return a dict with everything the My Profile page shows.

    user:        one User row -> u_id, f_name, l_name, email, u_photo,
                 is_mod, is_banned, bio
    preferences: cuisine names from Preferences
    friends:     User rows for that user's friends, each also carrying
                 date_of_friendship from Friends_with
    reviews:     that user's Review rows joined with Restaurant -> r_id,
                 r_name, price_range, r_photo, rating, comment, date

    TODO: replace with real queries once the models exist. `user` is
    ignored for now.
    """
    # Copies, so callers can't accidentally modify the sample data.
    return {
        "user": dict(SAMPLE_USER),
        "preferences": list(SAMPLE_PREFERENCES),
        "friends": [dict(f) for f in SAMPLE_FRIENDS],
        "reviews": [dict(r) for r in SAMPLE_REVIEWS],
    }
