from django.test import TestCase
from django.urls import reverse

# Create your tests here.


class BrowseUrlTests(TestCase):
    def test_root_displays_browse_page(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "browse.html")

    def test_browser_url_displays_browse_page(self):
        response = self.client.get(reverse("browse"))

        self.assertEqual(response.status_code, 200)
