from django.shortcuts import render
from .models import Movie

def home_view(request):
    return render(request, "movies/home.html")


def home_view(request):
    return render(request, "movies/home.html")


def movie_list_view(request):
    query = request.GET.get("q", "")
    category = request.GET.get("category", "")
    age_rating = request.GET.get("age_rating", "")

    movies = Movie.objects.order_by("-release_year")

    if query:
        movies = movies.filter(title__icontains=query)

    if category:
        movies = movies.filter(category=category)

    if age_rating:
        movies = movies.filter(age_rating=age_rating)

    context = {
        "movies": movies,
        "query": query,
        "category": category,
        "age_rating": age_rating,
        "categories": Movie.Category.choices,
        "age_ratings": Movie.AgeRating.choices,
    }
    return render(request, "movies/movie_list.html", context)


def movie_detail_view(request, movie_id):
    movie = Movie.objects.get(id=movie_id)
    cast = movie.cast.all()
    images = movie.images.all()
    reviews = movie.reviews.order_by("-created_at")

    context = {
        "movie": movie,
        "cast": cast,
        "images": images,
        "reviews": reviews,
    }
    return render(request, "movies/movie_detail.html", context)