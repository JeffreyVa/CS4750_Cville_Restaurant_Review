"""Database access for the Friends page."""
from django.db.models import Q

from .models import FriendsWith


def _user_row(user):
    return {
        "u_id": user.id,
        "f_name": user.first_name,
        "l_name": user.last_name,
        "email": user.email,
        "u_photo": user.u_photo,
    }


def load_friends_page_data(user):
    """Return the signed-in user and their friends with friendship dates."""
    friends = []
    friendships = (
        FriendsWith.objects.filter(Q(user_1=user) | Q(user_2=user))
        .select_related("user_1", "user_2")
    )

    for friendship in friendships:
        friend = (
            friendship.user_2
            if friendship.user_1_id == user.id
            else friendship.user_1
        )
        friends.append({
            "u_id": friend.id,
            "f_name": friend.first_name,
            "l_name": friend.last_name,
            "email": friend.email,
            "u_photo": friend.u_photo,
            "bio": friend.bio,
            "date_of_friendship": friendship.date_of_friendship,
        })

    return _user_row(user), friends
