from django.shortcuts import render

# Create your views here.
def browse(request):
    restaurants = [
        {'name': 'The Alley Light', 'cuisine': 'American', 'price': '$$$', 'rating': 4.8, 'reviews': 126, 'color': '#db8c65'},
        {'name': 'Mas Tapas', 'cuisine': 'Spanish', 'price': '$$', 'rating': 4.6, 'reviews': 302, 'color': '#cb635b'},
        {'name': 'Ivy Provisions', 'cuisine': 'Cafe', 'price': '$', 'rating': 4.4, 'reviews': 88, 'color': '#9cc17f'},
        {'name': 'Tavola', 'cuisine': 'Italian', 'price': '$$$', 'rating': 4.7, 'reviews': 210, 'color': '#e6a64a'},
        {'name': 'Guajiros Miami Eatery', 'cuisine': 'Cuban', 'price': '$$', 'rating': 4.5, 'reviews': 154, 'color': '#f3c05a'},
        {'name': 'Marco & Luca', 'cuisine': 'Chinese', 'price': '$', 'rating': 4.3, 'reviews': 67, 'color': '#b2639a'},
    ]
    return render(request, 'browse.html', {'restaurants': restaurants})
