from django.shortcuts import render, redirect
from actors.models import Actor
from .models import Movie, Review, MovieImage
from .forms import MovieForm, ReviewForm
from datetime import timedelta
from django.utils import timezone


def home_view(request):
    recent_movies = Movie.objects.order_by("-id")[:5]
    latest_reviews = Review.objects.order_by("-created_at")[:5]

    actors = Actor.objects.all()
    top_actors = sorted(actors, key=lambda actor: actor.movies.count(), reverse=True)[:4]

    week_ago = timezone.now() - timedelta(days=7)
    top_movies = []
    for movie in Movie.objects.all():
        scores = [review.score for review in movie.reviews.filter(created_at__gte=week_ago)]
        if scores:
            movie.week_rating = sum(scores) / len(scores)
            top_movies.append(movie)
    top_movies = sorted(top_movies, key=lambda movie: movie.week_rating, reverse=True)[:5]

    context = {
        "recent_movies": recent_movies,
        "top_actors": top_actors,
        "latest_reviews": latest_reviews,
        "top_movies": top_movies,
    }
    return render(request, "movies/home.html", context)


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

    if request.method == "POST":
        form = ReviewForm(request.POST)
        if form.is_valid():
            Review.objects.create(
                movie=movie,
                text=form.cleaned_data["text"],
                score=form.cleaned_data["score"],
            )
            return redirect("movies:movie_detail", movie_id=movie.id)
    else:
        form = ReviewForm()

    context = {
        "movie": movie,
        "cast": movie.cast.all(),
        "images": movie.images.all(),
        "reviews": movie.reviews.order_by("-created_at"),
        "form": form,
    }
    return render(request, "movies/movie_detail.html", context)


def movie_add_view(request):
    if request.method == "POST":
        form = MovieForm(request.POST, request.FILES)
        if form.is_valid():
            movie = form.save()
            return redirect("movies:movie_detail", movie_id=movie.id)
    else:
        form = MovieForm()

    context = {
        "form": form,
        "page_title": "Add Movie",
    }
    return render(request, "movies/movie_form.html", context)



def movie_edit_view(request, movie_id):
    movie = Movie.objects.get(id=movie_id)

    if request.method == "POST":
        form = MovieForm(request.POST, request.FILES, instance=movie)
        if form.is_valid():
            form.save()
            return redirect("movies:movie_detail", movie_id=movie.id)
    else:
        form = MovieForm(instance=movie)

    context = {
        "form": form,
        "movie": movie,
        "images": movie.images.all(),
        "page_title": "Edit Movie",
    }
    return render(request, "movies/movie_form.html", context)




def movie_delete_view(request, movie_id):
    movie = Movie.objects.get(id=movie_id)

    if request.method == "POST":
        movie.delete()
        return redirect("movies:movie_list")

    return render(request, "movies/movie_confirm_delete.html", {"movie": movie})



def gallery_add_view(request, movie_id):
    movie = Movie.objects.get(id=movie_id)

    if request.method == "POST":
        for image in request.FILES.getlist("images"):
            MovieImage.objects.create(movie=movie, image=image)

    return redirect("movies:movie_edit", movie_id=movie.id)


def gallery_delete_view(request, image_id):
    image = MovieImage.objects.get(id=image_id)
    movie_id = image.movie.id

    if request.method == "POST":
        image.delete()

    return redirect("movies:movie_edit", movie_id=movie_id)