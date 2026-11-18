"""Data access for the Cuisines page.

Everything the page reads from the database goes through
load_cuisines_page_data(). Today it returns sample data; once the Restaurant,
Cuisine and Review models exist, rewrite only that function's body. Keep the
same keys (they're the schema's column names) and the view and template
won't need to change.
"""

SAMPLE_ME = {
    "u_id": 4, "f_name": "Jamie", "l_name": "Rivera",
    "email": "jamie.rivera@example.com", "u_photo": None,
}


SAMPLE_ROWS = [
    {"cuisine": "American", "r_id": 3, "r_name": "Ivy Provisions",
     "price_range": "$", "r_photo": None, "avg_rating": 4.7, "num_reviews": 31},
    {"cuisine": "American", "r_id": 1, "r_name": "The Alley Light",
     "price_range": "$$$", "r_photo": None, "avg_rating": 4.5, "num_reviews": 58},
    {"cuisine": "American", "r_id": 11, "r_name": "Citizen Burger Bar",
     "price_range": "$$", "r_photo": None, "avg_rating": 4.1, "num_reviews": 77},
    {"cuisine": "Mexican", "r_id": 4, "r_name": "Taco Fiesta",
     "price_range": "$", "r_photo": None, "avg_rating": 3.4, "num_reviews": 22},
    {"cuisine": "Mexican", "r_id": 8, "r_name": "Guajiro Cantina",
     "price_range": "$$", "r_photo": None, "avg_rating": 4.2, "num_reviews": 40},
    {"cuisine": "Japanese", "r_id": 5, "r_name": "Sakura Sushi House",
     "price_range": "$$$", "r_photo": None, "avg_rating": 4.4, "num_reviews": 36},
    {"cuisine": "Japanese", "r_id": 9, "r_name": "Ramen Ichiban",
     "price_range": "$$", "r_photo": None, "avg_rating": 3.9, "num_reviews": 18},
    {"cuisine": "Spanish", "r_id": 2, "r_name": "Mas Tapas",
     "price_range": "$$", "r_photo": None, "avg_rating": 4.6, "num_reviews": 64},
    {"cuisine": "Mediterranean", "r_id": 2, "r_name": "Mas Tapas",
     "price_range": "$$", "r_photo": None, "avg_rating": 4.6, "num_reviews": 64},
    {"cuisine": "Mediterranean", "r_id": 12, "r_name": "Olive Branch Grill",
     "price_range": "$$", "r_photo": None, "avg_rating": 4.0, "num_reviews": 12},
    {"cuisine": "Italian", "r_id": 6, "r_name": "Tavola",
     "price_range": "$$$", "r_photo": None, "avg_rating": 4.8, "num_reviews": 89},
    {"cuisine": "Italian", "r_id": 10, "r_name": "Lampo Pizzeria",
     "price_range": "$$", "r_photo": None, "avg_rating": 4.5, "num_reviews": 53},
    {"cuisine": "Vietnamese", "r_id": 7, "r_name": "Pho 2 Go",
     "price_range": "$", "r_photo": None, "avg_rating": 4.3, "num_reviews": 27},
    {"cuisine": "Ethiopian", "r_id": 13, "r_name": "Addis Kitchen",
     "price_range": "$$", "r_photo": None, "avg_rating": None, "num_reviews": 0},
]


def load_cuisines_page_data(user):
    # Copies, so callers can't accidentally modify the sample data.
    return dict(SAMPLE_ME), [dict(r) for r in SAMPLE_ROWS]
