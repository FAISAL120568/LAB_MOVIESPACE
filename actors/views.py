from django.shortcuts import render
from .models import Actor


def actor_list_view(request):
    query = request.GET.get("q", "")
    actors = Actor.objects.order_by("name")

    if query:
        actors = actors.filter(name__icontains=query)

    context = {
        "actors": actors,
        "query": query,
    }
    return render(request, "actors/actor_list.html", context)


def actor_detail_view(request, actor_id):
    actor = Actor.objects.get(id=actor_id)
    movies = actor.movies.all()

    context = {
        "actor": actor,
        "movies": movies,
    }
    return render(request, "actors/actor_detail.html", context)