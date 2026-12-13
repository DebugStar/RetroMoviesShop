from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("Movies/", views.movies, name="movies"),
    path("movie/<int:pk>/", views.movie_detail, name="movie_detail"),
    path("movie/<int:pk>/like/", views.toggle_like_movie, name="toggle_like_movie"),
    path("movie/<int:pk>/add-to-cart/", views.add_to_cart, name="add_to_cart"),
    path("TvShows/", views.tvshows, name="tvshows"),
    path("TvShows/<int:pk>/", views.tvshow_detail, name="tvshow_detail"),
    path("comments/<int:pk>/delete/", views.delete_comment, name="delete_comment"),
    path("comments/<int:pk>/hide/", views.toggle_hide_comment, name="toggle_hide_comment"),
    path("comments/<int:pk>/report/", views.report_comment, name="report_comment"),
    path("reports/", views.reports_list, name="reports_list"),
    path("Users/", views.userslist, name="userslist"),
    path("Order/", views.order, name="order"),
    path("Order/<int:order_id>/discount/", views.discount_apply, name="discount_apply"),
    path("Subscriptions/", views.subscriptions, name="subscriptions"),
    path("AdminPanel/", views.admin_panel, name="admin_panel"),
    path("AdminPanel/Movies/", views.movie_manage, name="movie_manage"),
    path("AdminPanel/Movies/<int:pk>/edit/", views.movie_edit, name="movie_edit"),
    path("AdminPanel/Movies/<int:pk>/delete/", views.movie_delete, name="movie_delete"),
    path("AdminPanel/Genres/", views.genre_manage, name="genre_manage"),
    path("AdminPanel/Genres/add/", views.genre_add, name="genre_add"),
    path("AdminPanel/Genres/<int:pk>/delete/", views.genre_delete, name="genre_delete"),
    path("DiscountAdd/", views.discount_add, name="discount_add"),
    path("OrderHistory/", views.history, name="history"),
    path("profile/edit/", views.edit_profile, name="edit_profile"),
    path("profile/<str:username>/", views.profile, name="profile"),
    path("profile/<str:username>/toggle-block/", views.toggle_block_user, name="toggle_block_user"),
    path("", views.home, name="home"),
    path("MovieStatistics/", views.movie_statistics, name="movie_statistics"),
    path(
    "comments/<int:pk>/edit/",views.edit_comment,name="edit_comment")
]