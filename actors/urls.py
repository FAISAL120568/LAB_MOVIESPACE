from django.urls import path
from . import views

app_name = "actors"

urlpatterns = [
    path("", views.actor_list_view, name="actor_list"),
    path("<int:actor_id>/", views.actor_detail_view, name="actor_detail"),
]