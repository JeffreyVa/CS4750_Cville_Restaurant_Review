from datetime import date
from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, SimpleTestCase
from django.urls import reverse

from .data import load_friends_page_data
from .models import FriendsWith
from .views import friends_list

REMOVE_BUTTON = 'type="button" data-remove>Remove'
ME = {
    "u_id": 4,
    "f_name": "Jamie",
    "l_name": "Rivera",
    "email": "jamie@example.com",
    "u_photo": None,
}
FRIENDS = [
    {
        "u_id": 9,
        "f_name": "Dev",
        "l_name": "Patel",
        "email": "dev@example.com",
        "u_photo": None,
        "bio": "Biryani fan.",
        "date_of_friendship": date(2025, 12, 5),
    },
    {
        "u_id": 7,
        "f_name": "Chloe",
        "l_name": "Nguyen",
        "email": "chloe@example.com",
        "u_photo": None,
        "bio": "Pho fan.",
        "date_of_friendship": date(2025, 10, 15),
    },
    {
        "u_id": 12,
        "f_name": "Emma",
        "l_name": "Johnson",
        "email": "emma@example.com",
        "u_photo": None,
        "bio": "",
        "date_of_friendship": date(2026, 1, 8),
    },
]


class FriendsDataTests(SimpleTestCase):
    def test_loads_friendships_in_either_direction(self):
        user = SimpleNamespace(
            id=4,
            first_name="Jamie",
            last_name="Rivera",
            email="jamie@example.com",
            u_photo=None,
        )
        friend_started = SimpleNamespace(
            id=7,
            first_name="Chloe",
            last_name="Nguyen",
            email="chloe@example.com",
            u_photo=None,
            bio="Pho fan.",
        )
        friend_received = SimpleNamespace(
            id=9,
            first_name="Dev",
            last_name="Patel",
            email="dev@example.com",
            u_photo="https://example.com/dev.png",
            bio="Biryani fan.",
        )
        rows = [
            SimpleNamespace(
                user_1=user,
                user_1_id=user.id,
                user_2=friend_started,
                date_of_friendship=date(2025, 10, 15),
            ),
            SimpleNamespace(
                user_1=friend_received,
                user_1_id=friend_received.id,
                user_2=user,
                date_of_friendship=date(2025, 12, 5),
            ),
        ]

        with patch.object(FriendsWith.objects, "filter") as filter_friendships:
            filter_friendships.return_value.select_related.return_value = rows
            me, friends = load_friends_page_data(user)

        self.assertEqual(me["u_id"], user.id)
        self.assertEqual([friend["f_name"] for friend in friends], ["Chloe", "Dev"])
        self.assertEqual(friends[1]["u_photo"], friend_received.u_photo)
        self.assertEqual(friends[1]["date_of_friendship"], date(2025, 12, 5))
        filter_friendships.return_value.select_related.assert_called_once_with(
            "user_1", "user_2"
        )


class _AuthenticatedUser:
    is_authenticated = True

    def get_short_name(self):
        return "Jamie"


class FriendsPageTests(SimpleTestCase):
    def get(self, **params):
        request = RequestFactory().get(reverse("friends"), params)
        request.user = _AuthenticatedUser()
        request._messages = []

        with patch(
            "friends.views.load_friends_page_data",
            return_value=(dict(ME), [dict(friend) for friend in FRIENDS]),
        ):
            return friends_list(request)

    def test_page_lists_friends_from_the_data_source(self):
        response = self.get()

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Chloe Nguyen")
        self.assertContains(response, "Friends since Oct 15, 2025")

    def test_search_filters_by_name(self):
        response = self.get(q="dev")

        self.assertContains(response, "Dev Patel")
        self.assertNotContains(response, "Chloe Nguyen")

    def test_search_with_no_match_shows_empty_state(self):
        response = self.get(q="zzz")

        self.assertContains(response, "No friends match")
        self.assertNotContains(response, 'id="emptyState" hidden')

    def test_empty_state_is_hidden_when_friends_exist(self):
        self.assertContains(self.get(), 'id="emptyState" hidden')

    def test_sort_by_name(self):
        content = self.get(sort="name").content.decode()
        positions = [
            content.index(f'data-name="{name}"')
            for name in ("Chloe Nguyen", "Dev Patel", "Emma Johnson")
        ]

        self.assertEqual(positions, sorted(positions))

    def test_dialogs_and_card_template_render(self):
        response = self.get()

        self.assertContains(response, 'id="addDialog"')
        self.assertContains(response, 'id="removeDialog"')
        self.assertContains(response, 'id="friendCardTemplate"')
        self.assertContains(response, REMOVE_BUTTON, count=len(FRIENDS) + 1)
