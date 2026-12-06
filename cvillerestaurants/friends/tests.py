import json
from contextlib import nullcontext
from datetime import date
from types import SimpleNamespace
from unittest.mock import Mock, patch

from django.test import RequestFactory, SimpleTestCase
from django.urls import reverse

from .data import load_friends_page_data
from .models import FriendRequest, FriendsWith
from .views import (
    accept_friend_request,
    add_friend,
    friend_requests,
    friends_list,
    remove_friend,
)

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

    def __init__(self, user_id=4):
        self.pk = user_id
        self.id = user_id

    def get_short_name(self):
        return "Jamie"


class FriendRequestViewTests(SimpleTestCase):
    def setUp(self):
        self.user = _AuthenticatedUser()
        self.friend = SimpleNamespace(
            id=9,
            pk=9,
            first_name="Dev",
            last_name="Patel",
            email="dev@example.com",
            u_photo=None,
            bio="Biryani fan.",
            get_full_name=lambda: "Dev Patel",
        )
        self.user_model = SimpleNamespace(
            DoesNotExist=type("DoesNotExist", (Exception,), {}),
            objects=Mock(),
        )
        self.user_model.objects.get.return_value = self.friend
        (
            self.user_model.objects.select_for_update.return_value
            .filter.return_value.order_by.return_value.values_list.return_value
        ) = [4, 9]

    def _post(self, path, data):
        request = RequestFactory().post(path, data)
        request.user = self.user
        return request

    def _atomic_patch(self):
        return patch("friends.views.transaction.atomic", return_value=nullcontext())

    def test_lists_only_incoming_friend_requests_with_sender_details(self):
        request = RequestFactory().get("/friends/requests/")
        request.user = self.user
        pending = SimpleNamespace(sender=self.friend, sender_id=self.friend.pk)
        requests = Mock()
        requests.select_related.return_value.order_by.return_value = [pending]

        with patch.object(
            FriendRequest.objects,
            "filter",
            return_value=requests,
        ) as filter_requests:
            response = friend_requests(request)

        filter_requests.assert_called_once_with(recipient=self.user)
        response_data = json.loads(response.content)
        self.assertEqual(len(response_data["requests"]), 1)
        self.assertEqual(response_data["requests"][0]["name"], "Dev Patel")
        self.assertEqual(response_data["requests"][0]["sender_id"], self.friend.pk)

    def test_sends_request_when_no_friendship_or_reverse_request_exists(self):
        request = self._post("/friends/add/", {"email": self.friend.email})
        friendships = Mock()
        friendships.exists.return_value = False
        incoming = Mock()
        incoming.filter.return_value.first.return_value = None
        outgoing = Mock()
        outgoing.exists.return_value = False

        with (
            self._atomic_patch(),
            patch("friends.views.get_user_model", return_value=self.user_model),
            patch.object(FriendsWith.objects, "filter", return_value=friendships),
            patch.object(
                FriendRequest.objects,
                "select_for_update",
                return_value=incoming,
            ),
            patch.object(FriendRequest.objects, "filter", return_value=outgoing),
            patch.object(FriendRequest.objects, "create") as create_request,
        ):
            response = add_friend(request)

        self.assertEqual(response.status_code, 201)
        response_data = json.loads(response.content)
        self.assertEqual(response_data["status"], "pending")
        self.assertEqual(response_data["message"], "Friend request sent.")
        create_request.assert_called_once_with(
            sender=self.user,
            recipient=self.friend,
        )

    def test_returns_already_friends_error(self):
        request = self._post("/friends/add/", {"email": self.friend.email})
        friendships = Mock()
        friendships.exists.return_value = True

        with (
            self._atomic_patch(),
            patch("friends.views.get_user_model", return_value=self.user_model),
            patch.object(FriendsWith.objects, "filter", return_value=friendships),
        ):
            response = add_friend(request)

        self.assertEqual(response.status_code, 409)
        self.assertEqual(
            json.loads(response.content)["error"],
            "You're already friends.",
        )

    def test_accepts_reverse_request_and_creates_friendship(self):
        request = self._post("/friends/add/", {"email": self.friend.email})
        friendships = Mock()
        friendships.exists.return_value = False
        incoming_request = Mock()
        incoming = Mock()
        incoming.filter.return_value.first.return_value = incoming_request
        friendship = SimpleNamespace(
            date_of_friendship=date(2026, 12, 6),
        )
        pending_requests = Mock()

        with (
            self._atomic_patch(),
            patch("friends.views.get_user_model", return_value=self.user_model),
            patch.object(FriendsWith.objects, "filter", return_value=friendships),
            patch.object(
                FriendsWith.objects,
                "get_or_create",
                return_value=(friendship, True),
            ) as create_friendship,
            patch.object(
                FriendRequest.objects,
                "select_for_update",
                return_value=incoming,
            ),
            patch.object(
                FriendRequest.objects,
                "filter",
                return_value=pending_requests,
            ) as filter_requests,
        ):
            response = add_friend(request)

        self.assertEqual(response.status_code, 200)
        response_data = json.loads(response.content)
        self.assertEqual(response_data["status"], "friends")
        self.assertEqual(response_data["friend"]["name"], "Dev Patel")
        create_friendship.assert_called_once()
        filter_requests.return_value.delete.assert_called_once()

    def test_removes_existing_friendship(self):
        request = self._post("/friends/remove/", {"friend_id": "9"})
        friendships = Mock()
        friendships.delete.return_value = (1, {"friends.FriendsWith": 1})

        with (
            self._atomic_patch(),
            patch.object(FriendsWith.objects, "filter", return_value=friendships),
        ):
            response = remove_friend(request)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(json.loads(response.content), {"ok": True})

    def test_accepts_incoming_request_and_removes_pending_row(self):
        request = self._post("/friends/requests/accept/", {"sender_id": "9"})
        incoming_request = SimpleNamespace(sender=self.friend, sender_id=9)
        incoming = Mock()
        incoming.filter.return_value.first.return_value = incoming_request
        no_friendship = Mock()
        no_friendship.first.return_value = None
        friendship = SimpleNamespace(date_of_friendship=date(2026, 12, 6))
        removed_requests = Mock()
        remaining_requests = Mock()
        remaining_requests.count.return_value = 0

        with (
            self._atomic_patch(),
            patch("friends.views.get_user_model", return_value=self.user_model),
            patch.object(
                FriendRequest.objects,
                "select_for_update",
                return_value=incoming,
            ),
            patch.object(
                FriendsWith.objects,
                "filter",
                return_value=no_friendship,
            ),
            patch.object(
                FriendsWith.objects,
                "get_or_create",
                return_value=(friendship, True),
            ) as create_friendship,
            patch.object(
                FriendRequest.objects,
                "filter",
                side_effect=[removed_requests, remaining_requests],
            ) as filter_requests,
        ):
            response = accept_friend_request(request)

        self.assertEqual(response.status_code, 200)
        response_data = json.loads(response.content)
        self.assertEqual(response_data["status"], "friends")
        self.assertEqual(response_data["friend"]["name"], "Dev Patel")
        self.assertEqual(response_data["pending_request_count"], 0)
        create_friendship.assert_called_once()
        removed_requests.delete.assert_called_once()
        self.assertEqual(filter_requests.call_count, 2)


class FriendsPageTests(SimpleTestCase):
    def get(self, **params):
        request = RequestFactory().get(reverse("friends"), params)
        request.user = _AuthenticatedUser()
        request._messages = []

        with patch(
            "friends.views.load_friends_page_data",
            return_value=(dict(ME), [dict(friend) for friend in FRIENDS]),
        ), patch("friends.views.FriendRequest.objects.filter") as pending_requests:
            pending_requests.return_value.count.return_value = 0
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
        self.assertContains(response, 'id="friendRequestsDialog"')
        self.assertContains(response, 'id="friendRequestsBtn"')
        self.assertContains(response, 'id="friendCardTemplate"')
        self.assertContains(response, REMOVE_BUTTON, count=len(FRIENDS) + 1)
