from django.urls import path

from . import views


urlpatterns = [
    path("single/start/", views.single_start),
    path("single/<str:game_id>/", views.single_detail),
    path("single/<str:game_id>/select/", views.single_select),
    path("single/<str:game_id>/open/", views.single_open),
    path("single/<str:game_id>/decision/", views.single_decision),
    path("single/<str:game_id>/reveal/", views.single_reveal),
    path("rooms/create/", views.room_create),
    path("rooms/join/", views.room_join),
    path("rooms/<str:code>/", views.room_detail),
    path("rooms/<str:code>/select/", views.room_select),
    path("rooms/<str:code>/open/", views.room_open),
    path("rooms/<str:code>/decision/", views.room_decision),
    path("rooms/<str:code>/reset/", views.room_reset),
    path("rooms/<str:code>/judge-offer/", views.room_judge_offer),
    path("rooms/<str:code>/open-next-round/", views.room_open_next_round),
    path("rooms/<str:code>/join-next-round/", views.room_join_next_round),
    path("history/", views.history_list),
]
