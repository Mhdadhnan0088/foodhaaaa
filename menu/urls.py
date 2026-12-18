from django.urls import path

from . import views

app_name = "menu"
urlpatterns = [
    path("", views.food_list, name="food_list"),
    path("food/<int:pk>/", views.food_detail, name="food_detail"),
    path("restaurants/", views.restaurant_list, name="restaurant_list"),
]
