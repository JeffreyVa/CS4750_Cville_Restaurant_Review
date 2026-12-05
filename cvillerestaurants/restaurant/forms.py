from django import forms


class ReviewForm(forms.Form):
    rating = forms.IntegerField(
        min_value=1,
        max_value=5,
        widget=forms.RadioSelect(
            choices=[(rating, rating) for rating in range(5, 0, -1)],
            attrs={"class": "star-rating__input"},
        ),
    )
    comment = forms.CharField(
        required=False,
        widget=forms.Textarea(
            attrs={
                "class": "textarea",
                "rows": 4,
                "placeholder": "What did you think? (optional)",
            }
        ),
    )
