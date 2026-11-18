from django.test import TestCase
from django.urls import reverse

from .data import load_friends_page_data

REMOVE_BUTTON = 'type="button" data-remove>Remove'


class FriendsDataTests(TestCase):
    def test_data_uses_schema_column_names(self):
        me, friends = load_friends_page_data(user=None)
        self.assertLessEqual({"u_id", "f_name", "l_name", "email", "u_photo"}, me.keys())
        for f in friends:
            self.assertLessEqual(
                {"u_id", "f_name", "l_name", "email", "u_photo", "bio", "date_of_friendship"},
                f.keys(),
            )

    def test_returns_copies(self):
        _, friends = load_friends_page_data(user=None)
        friends[0]["f_name"] = "Changed"
        _, again = load_friends_page_data(user=None)
        self.assertNotEqual(again[0]["f_name"], "Changed")


class FriendsPageTests(TestCase):
    def get(self, **params):
        return self.client.get(reverse("friends"), params)

    def test_page_lists_sample_friends(self):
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

    def test_empty_state_hidden_when_friends_exist(self):
        self.assertContains(self.get(), 'id="emptyState" hidden')

    def test_sort_by_name(self):
        names = [f["name"] for f in self.get(sort="name").context["friends"]]
        self.assertEqual(names, sorted(names, key=str.lower))

    def test_dialogs_and_card_template_render(self):
        response = self.get()
        self.assertContains(response, 'id="addDialog"')
        self.assertContains(response, 'id="removeDialog"')
        self.assertContains(response, 'id="friendCardTemplate"')
        # One Remove button per friend, plus one in the blank card template.
        self.assertContains(response, REMOVE_BUTTON, count=len(response.context["friends"]) + 1)
