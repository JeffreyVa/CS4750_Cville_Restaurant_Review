from django.test import SimpleTestCase

from .forms import ReviewForm


class ReviewFormTests(SimpleTestCase):
    def test_star_choices_match_the_reversed_star_layout(self):
        choices = list(ReviewForm()["rating"])

        self.assertEqual(
            [int(choice.choice_label) for choice in choices],
            [5, 4, 3, 2, 1],
        )

    def test_comment_is_optional(self):
        form = ReviewForm({"rating": "4", "comment": ""})

        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["rating"], 4)
        self.assertEqual(form.cleaned_data["comment"], "")

    def test_rating_must_be_between_one_and_five(self):
        for rating in ("0", "6", "not-a-number", ""):
            with self.subTest(rating=rating):
                form = ReviewForm({"rating": rating, "comment": ""})
                self.assertFalse(form.is_valid())
