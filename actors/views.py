from django.shortcuts import render, redirect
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


def actor_add_view(request):
    error = ""

    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        bio = request.POST.get("bio", "").strip()
        avatar = request.FILES.get("avatar")

        if name and bio and avatar:
            Actor.objects.create(name=name, bio=bio, avatar=avatar)
            return redirect("actors:actor_list")

        error = "Name, bio and avatar are all required."

    context = {
        "error": error,
        "page_title": "Add Actor",
    }
    return render(request, "actors/actor_form.html", context)


def actor_edit_view(request, actor_id):
    actor = Actor.objects.get(id=actor_id)
    error = ""

    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        bio = request.POST.get("bio", "").strip()
        avatar = request.FILES.get("avatar")

        if name and bio:
            actor.name = name
            actor.bio = bio
            if avatar:
                actor.avatar = avatar
            actor.save()
            return redirect("actors:actor_detail", actor_id=actor.id)

        error = "Name and bio are required."

    context = {
        "actor": actor,
        "error": error,
        "page_title": "Edit Actor",
    }
    return render(request, "actors/actor_form.html", context)


def actor_delete_view(request, actor_id):
    actor = Actor.objects.get(id=actor_id)

    if request.method == "POST":
        actor.delete()
        return redirect("actors:actor_list")

    return render(request, "actors/actor_confirm_delete.html", {"actor": actor})