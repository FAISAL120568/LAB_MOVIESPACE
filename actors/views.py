from django.shortcuts import render, redirect
from .models import Actor
from .forms import ActorForm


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
    if request.method == "POST":
        form = ActorForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect("actors:actor_list")
    else:
        form = ActorForm()

    context = {
        "form": form,
        "page_title": "Add Actor",
    }
    return render(request, "actors/actor_form.html", context)


def actor_edit_view(request, actor_id):
    actor = Actor.objects.get(id=actor_id)

    if request.method == "POST":
        form = ActorForm(request.POST, request.FILES, instance=actor)
        if form.is_valid():
            form.save()
            return redirect("actors:actor_detail", actor_id=actor.id)
    else:
        form = ActorForm(instance=actor)

    context = {
        "form": form,
        "actor": actor,
        "page_title": "Edit Actor",
    }
    return render(request, "actors/actor_form.html", context)


def actor_delete_view(request, actor_id):
    actor = Actor.objects.get(id=actor_id)

    if request.method == "POST":
        actor.delete()
        return redirect("actors:actor_list")

    return render(request, "actors/actor_confirm_delete.html", {"actor": actor})