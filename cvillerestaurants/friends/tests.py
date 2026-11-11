from django.test import TestCase
from django.urls import reverse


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
        self.assertContains(self.get(q="zzz"), "No friends match")

    def test_remove_buttons_and_confirm_dialog_render(self):
        response = self.get()
        self.assertContains(response, 'id="removeDialog"')
        self.assertContains(response, 'type="button" data-remove>Remove',
                            count=len(response.context["friends"]))

    def test_sort_by_name(self):
        names = [f["name"] for f in self.get(sort="name").context["friends"]]
        self.assertEqual(names, sorted(names, key=str.lower))
