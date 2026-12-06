from django.shortcuts import render, redirect
from actors.models import Actor
from .models import Movie, Review, MovieImage

def home_view(request):
    recent_movies = Movie.objects.order_by("-id")[:5]
    latest_reviews = Review.objects.order_by("-created_at")[:5]

    actors = Actor.objects.all()
    top_actors = sorted(actors, key=lambda actor: actor.movies.count(), reverse=True)[:4]

    context = {
        "recent_movies": recent_movies,
        "top_actors": top_actors,
        "latest_reviews": latest_reviews,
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
    error = ""

    if request.method == "POST":
        text = request.POST.get("text", "").strip()
        score = request.POST.get("score", "")

        if text and score in ["1", "2", "3", "4", "5"]:
            Review.objects.create(movie=movie, text=text, score=int(score))
            return redirect("movies:movie_detail", movie_id=movie.id)

        error = "Please write a review and choose a score from 1 to 5."

    context = {
        "movie": movie,
        "cast": movie.cast.all(),
        "images": movie.images.all(),
        "reviews": movie.reviews.order_by("-created_at"),
        "error": error,
    }
    return render(request, "movies/movie_detail.html", context)


def movie_add_view(request):
    error = ""

    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        description = request.POST.get("description", "").strip()
        release_year = request.POST.get("release_year", "").strip()
        category = request.POST.get("category", "")
        age_rating = request.POST.get("age_rating", "")
        cast_ids = request.POST.getlist("cast")
        image = request.FILES.get("featured_image")

        valid_categories = [value for value, label in Movie.Category.choices]
        valid_ratings = [value for value, label in Movie.AgeRating.choices]

        if (title and description and release_year.isdigit()
                and category in valid_categories
                and age_rating in valid_ratings and image):
            movie = Movie.objects.create(
                title=title,
                description=description,
                release_year=int(release_year),
                category=category,
                age_rating=age_rating,
                featured_image=image,
            )
            for actor_id in cast_ids:
                movie.cast.add(Actor.objects.get(id=actor_id))
            return redirect("movies:movie_detail", movie_id=movie.id)

        error = "Please fill all fields correctly and choose a poster image."

    context = {
        "error": error,
        "page_title": "Add Movie",
        "categories": Movie.Category.choices,
        "age_ratings": Movie.AgeRating.choices,
        "actors": Actor.objects.order_by("name"),
    }
    return render(request, "movies/movie_form.html", context)


def movie_edit_view(request, movie_id):
    movie = Movie.objects.get(id=movie_id)
    error = ""

    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        description = request.POST.get("description", "").strip()
        release_year = request.POST.get("release_year", "").strip()
        category = request.POST.get("category", "")
        age_rating = request.POST.get("age_rating", "")
        cast_ids = request.POST.getlist("cast")
        image = request.FILES.get("featured_image")

        valid_categories = [value for value, label in Movie.Category.choices]
        valid_ratings = [value for value, label in Movie.AgeRating.choices]

        if (title and description and release_year.isdigit()
                and category in valid_categories
                and age_rating in valid_ratings):
            movie.title = title
            movie.description = description
            movie.release_year = int(release_year)
            movie.category = category
            movie.age_rating = age_rating
            if image:
                movie.featured_image = image
            movie.save()

            movie.cast.clear()
            for actor_id in cast_ids:
                movie.cast.add(Actor.objects.get(id=actor_id))
            return redirect("movies:movie_detail", movie_id=movie.id)

        error = "Please fill all fields correctly."

    context = {
        "movie": movie,
        "error": error,
        "page_title": "Edit Movie",
        "categories": Movie.Category.choices,
        "age_ratings": Movie.AgeRating.choices,
        "actors": Actor.objects.order_by("name"),
        "selected_cast": [actor.id for actor in movie.cast.all()],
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