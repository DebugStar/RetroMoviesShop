from decimal import Decimal
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.shortcuts import render, get_object_or_404, redirect
from .models import (
    Movie, TvShow, Comment, Report, Administrator,
    LikedMovie, RecommendedMovie, Cart, Order, Discount,
)
from .forms import (
    ProfileForm, UserForm, CommentForm, MovieForm, GenreForm,
    PersonRoleFormSet, DiscountForm, ApplyDiscountForm,
)
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.views.decorators.http import require_POST
from django.db.models import Avg, Count, Q, F
from django.db import transaction
from django.utils import timezone
from .models import Genre
from .search import search_movies, apply_filters, apply_sort, SORT_OPTIONS

MOVIE_PRICE = Decimal("9.99")

# Create your views here.
def home(request):
    recommended_movies = []
    if request.user.is_authenticated:
        recommended_movies = RecommendedMovie.objects.filter(
            user=request.user
        ).select_related("movie")
    return render(request, "home.html", {"recommended_movies": recommended_movies})

staff_required = user_passes_test(lambda u: u.is_active and u.is_staff)


@login_required
@staff_required
def admin_panel(request):
    admin_profile, _ = Administrator.objects.get_or_create(user=request.user)
    context = {
        "admin_profile": admin_profile,
        "movie_count": Movie.objects.count(),
        "genre_count": Genre.objects.count(),
    }
    return render(request, "admin_panel.html", context)


@login_required
@staff_required
def movie_manage(request):
    query = request.GET.get("q", "").strip()
    items = Movie.objects.prefetch_related("genres").order_by("title")
    if query:
        items = items.filter(title__icontains=query)
    page = Paginator(items, 25).get_page(request.GET.get("page"))
    return render(request, "movie_manage.html", {"movies": page, "page_obj": page, "query": query})


@login_required
@staff_required
def movie_edit(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    if request.method == "POST":
        form = MovieForm(request.POST, instance=movie)
        formset = PersonRoleFormSet(request.POST, instance=movie)
        if form.is_valid() and formset.is_valid():
            with transaction.atomic():
                form.save()
                formset.save()
            messages.success(request, f"Movie \"{movie.title}\" has been updated.")
            return redirect("movie_manage")
    else:
        form = MovieForm(instance=movie)
        formset = PersonRoleFormSet(instance=movie)
    return render(request, "movie_edit.html", {"form": form, "formset": formset, "movie": movie})


@login_required
@staff_required
def movie_delete(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    if request.method == "POST":
        title = movie.title
        movie.delete()
        messages.success(request, f"Movie \"{title}\" has been deleted.")
        return redirect("movie_manage")
    return render(request, "confirm_delete.html", {
        "object_type": "movie",
        "object_name": movie.title,
        "warning": "All comments and cast/crew roles of this movie will be deleted too.",
        "cancel_url": "movie_manage",
    })


@login_required
@staff_required
def genre_manage(request):
    genres = Genre.objects.annotate(
        movie_count=Count("movie", distinct=True),
        tvshow_count=Count("tvshow", distinct=True),
    ).order_by("name")
    return render(request, "genre_manage.html", {"genres": genres})


@login_required
@staff_required
def genre_delete(request, pk):
    genre = get_object_or_404(Genre, pk=pk)
    if request.method == "POST":
        name = genre.name
        genre.delete()
        messages.success(request, f"Genre \"{name}\" has been deleted.")
        return redirect("genre_manage")
    used = genre.movie_set.count() + genre.tvshow_set.count()
    return render(request, "confirm_delete.html", {
        "object_type": "genre",
        "object_name": genre.name,
        "warning": f"This genre will be removed from {used} movie(s)/TV show(s). The movies themselves stay." if used else "",
        "cancel_url": "genre_manage",
    })


@login_required
@staff_required
def genre_add(request):
    if request.method == "POST":
        form = GenreForm(request.POST)
        if form.is_valid():
            admin_profile, _ = Administrator.objects.get_or_create(user=request.user)
            with transaction.atomic():
                genre = form.save()
                Administrator.objects.filter(pk=admin_profile.pk).update(
                    genres_added_count=F("genres_added_count") + 1
                )
            messages.success(request, f"Genre \"{genre.name}\" has been added.")
            return redirect("genre_manage")
    else:
        form = GenreForm()
    return render(request, "genre_add.html", {"form": form})


# Admin: add a new discount code
@login_required
@staff_required
def discount_add(request):
    if request.method == "POST":
        form = DiscountForm(request.POST)
        if form.is_valid():
            admin_profile, _ = Administrator.objects.get_or_create(user=request.user)
            discount = form.save(commit=False)
            discount.created_by = admin_profile
            discount.save()
            messages.success(request, f"Discount code \"{discount.code}\" has been added.")
            return redirect("discount_add")
        messages.error(request, "Invalid discount data or code already exists.")
    else:
        form = DiscountForm()

    discounts = Discount.objects.select_related("order").order_by("-added_at", "-id")
    return render(request, "discount_add.html", {"form": form, "discounts": discounts})


# Client: view order history
@login_required
def history(request):
    orders = (
        Order.objects.filter(user=request.user)
        .select_related("cart", "discount")
        .prefetch_related("cart__movies")
        .order_by("-created_at", "-id")
    )
    return render(request, "history.html", {"orders": orders})


def _get_active_cart(user):
    cart = Cart.objects.filter(user=user, is_ordered=False).first()
    if cart is None:
        cart = Cart.objects.create(user=user)
    return cart


# Client: add movie to active cart
@login_required
@require_POST
def add_to_cart(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    cart = _get_active_cart(request.user)

    if cart.movies.filter(pk=movie.pk).exists():
        messages.info(request, f"\"{movie.title}\" is already in your cart.")
    else:
        cart.movies.add(movie)
        cart.quantity = cart.movies.count()
        cart.total = MOVIE_PRICE * cart.quantity
        cart.save()
        messages.success(request, f"\"{movie.title}\" added to your cart.")

    return redirect("movie_detail", pk=movie.pk)


# Client: cart and checkout / payment window
@login_required
def order(request):
    cart = _get_active_cart(request.user)
    pending_order = (
        Order.objects.filter(user=request.user, status="Pending")
        .select_related("cart", "discount")
        .prefetch_related("cart__movies")
        .first()
    )

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "remove":
            movie_id = request.POST.get("movie_id")
            cart.movies.remove(movie_id)
            cart.quantity = cart.movies.count()
            cart.total = MOVIE_PRICE * cart.quantity
            cart.save()
            messages.success(request, "Movie removed from cart.")
            return redirect("order")

        if action == "create_order" and cart.quantity > 0 and pending_order is None:
            last_order = Order.objects.order_by("-order_number").first()
            next_number = (last_order.order_number + 1) if last_order else 1001
            cart.is_ordered = True
            cart.save()
            Order.objects.create(
                user=request.user,
                cart=cart,
                order_number=next_number,
                total=cart.total,
                status="Pending",
            )
            messages.success(request, f"Order #{next_number} created. You can apply a discount code or pay.")
            return redirect("order")

        if action == "pay" and pending_order is not None:
            pending_order.status = "Paid"
            pending_order.save(update_fields=["status"])
            messages.success(request, f"Order #{pending_order.order_number} has been paid!")
            return redirect("history")

    return render(request, "order.html", {
        "cart": cart,
        "cart_movies": cart.movies.all(),
        "pending_order": pending_order,
        "movie_price": MOVIE_PRICE,
    })


# Client: apply a discount code to a pending order
@login_required
def discount_apply(request, order_id):
    user_order = get_object_or_404(Order, pk=order_id, user=request.user)

    if user_order.status != "Pending":
        messages.error(request, "Discount can only be applied to pending orders.")
        return redirect("order")

    if hasattr(user_order, "discount"):
        messages.info(request, "This order already has a discount code applied.")
        return redirect("order")

    if request.method == "POST":
        form = ApplyDiscountForm(request.POST)
        if form.is_valid():
            code = form.cleaned_data["code"].strip()
            today = timezone.localdate()
            discount = Discount.objects.filter(code__iexact=code).first()

            # Check if code exists, is unused, and within valid dates
            if (
                discount is not None
                and discount.order is None
                and discount.valid_from <= today <= discount.valid_to
            ):
                multiplier = Decimal(str(1 - discount.percent / 100))
                user_order.total = (user_order.total * multiplier).quantize(Decimal("0.01"))
                user_order.save(update_fields=["total"])
                discount.order = user_order
                discount.save(update_fields=["order"])
                messages.success(
                    request,
                    f"Discount \"{discount.code}\" (-{discount.percent}%) applied!",
                )
                return redirect("order")

            messages.error(request, "Discount code is invalid or expired.")
    else:
        form = ApplyDiscountForm()

    return render(request, "discount_apply.html", {"form": form, "order": user_order})

def subscriptions(request):
    return render(request, "subscriptions.html")

def movies(request):
    query = request.GET.get("q", "").strip()
    items = Movie.objects.prefetch_related("genres")
    items, filters = apply_filters(items, request.GET)
    items, keywords = search_movies(items, query)
    items, sort = apply_sort(items, request.GET.get("sort", ""), bool(keywords))

    page = Paginator(items, 24).get_page(request.GET.get("page"))

    params = request.GET.copy()
    params.pop("page", None)

    return render(request, "movies.html", {
        "movies": page,
        "page_obj": page,
        "query": query,
        "keywords": keywords,
        "filters": filters,
        "sort": sort,
        "sort_options": SORT_OPTIONS,
        "genres": Genre.objects.order_by("name"),
        "extra_query": params.urlencode(),
        "is_filtered": bool(keywords) or any(filters.values()),
    })


def tvshows(request):
    items = TvShow.objects.prefetch_related("genres").order_by("-year", "title")
    page = Paginator(items, 24).get_page(request.GET.get("page"))
    return render(request, "tvshows.html", {"tvshows": page, "page_obj": page})



def movie_detail(request, pk):
    movie = get_object_or_404(
        Movie.objects.prefetch_related("genres"),
        pk=pk
    )

    already_reviewed = False
    is_liked = False

    if request.user.is_authenticated:
        already_reviewed = Comment.objects.filter(
            user=request.user,
            movie=movie
        ).exists()
        is_liked = LikedMovie.objects.filter(
            user=request.user,
            movie=movie
        ).exists()

    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect("login")

        if already_reviewed:
            messages.error(
                request,
                "You have already reviewed this movie."
            )
            return redirect("movie_detail", pk=movie.pk)

        form = CommentForm(request.POST)

        if form.is_valid():
            comment = form.save(commit=False)
            comment.user = request.user
            comment.movie = movie
            comment.save()

            return redirect("movie_detail", pk=movie.pk)
    else:
        form = CommentForm()

    comments = movie.comments.select_related("user")

    return render(request, "movie_detail.html", {
        "movie": movie,
        "comments": comments,
        "form": form,
        "already_reviewed": already_reviewed,
        "is_liked": is_liked,
    })


# Client: mark or unmark a movie as liked
@login_required
@require_POST
def toggle_like_movie(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    liked = LikedMovie.objects.filter(user=request.user, movie=movie).first()

    if liked:
        liked.delete()
        if movie.likes_count > 0:
            movie.likes_count -= 1
            movie.save(update_fields=["likes_count"])
        messages.info(request, f"Removed \"{movie.title}\" from favourites.")
    else:
        LikedMovie.objects.create(user=request.user, movie=movie)
        movie.likes_count += 1
        movie.save(update_fields=["likes_count"])
        messages.success(request, f"Added \"{movie.title}\" to favourites!")

    return redirect("movie_detail", pk=movie.pk)


def tvshow_detail(request, pk):
    tvshow = get_object_or_404(TvShow.objects.prefetch_related("genres"), pk=pk)
    
    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect("login")
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.user = request.user
            comment.tvshow = tvshow
            comment.save()
            return redirect("tvshow_detail", pk=tvshow.pk)
    else:
        form = CommentForm()

    comments = tvshow.comments.select_related("user")
    return render(request, "tvshow_detail.html", {
        "tvshow": tvshow,
        "comments": comments,
        "form": form,
    })

@login_required
@user_passes_test(lambda u: u.is_staff or u.has_perm("MovieWebsite.can_block_users"))
def userslist(request):
    users = User.objects.all()
    return render(request, "userslist.html", {"users": users})

@login_required
def profile(request, username):
    profile_user = get_object_or_404(User, username = username)

    user_profile = profile_user.profile

    return render(request, "profile.html", {
        "profile_user": profile_user,
        "profile": user_profile,
    })

@login_required
def edit_profile(request):
    profile = request.user.profile

    if request.method == "POST":
        user_form = UserForm(request.POST, instance=request.user)
        profile_form = ProfileForm(request.POST, instance=profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            return redirect("profile", username=request.user.username)
    else:
        user_form = UserForm(instance=request.user)
        profile_form = ProfileForm(instance=profile)
    return render(request, "edit_profile.html", {
        "user_form": user_form,
        "profile_form": profile_form,
    })


@login_required
@require_POST
def toggle_block_user(request, username):
    if not request.user.has_perm("MovieWebsite.can_block_users"):
        raise PermissionDenied

    target = get_object_or_404(User, username=username)

    if target == request.user:
        messages.error(request, "You cannot block yourself.")
    elif target.is_superuser or target.groups.filter(name="Moderator").exists():
        messages.error(request, "You cannot block this user.")
    else:
        target.is_active = not target.is_active
        target.save(update_fields=["is_active"])
        state = "unblocked" if target.is_active else "blocked"
        messages.success(request, f"User {target.username} has been {state}.")

    return redirect("profile", username=username)


def _can_moderate(user):
    return user.is_staff or user.has_perm("MovieWebsite.can_block_users")


def _back_to_item(comment):
    if comment.movie_id:
        return redirect("movie_detail", pk=comment.movie_id)
    return redirect("tvshow_detail", pk=comment.tvshow_id)


@login_required
@require_POST
def delete_comment(request, pk):
    comment = get_object_or_404(Comment, pk=pk)

    if comment.user != request.user:
        raise PermissionDenied

    comment.delete()
    messages.success(request, "Comment deleted")
    return _back_to_item(comment)

@login_required
@require_POST
def toggle_hide_comment(request, pk):
    if not _can_moderate(request.user):
        raise PermissionDenied

    comment = get_object_or_404(Comment, pk=pk)
    comment.is_hidden= not comment.is_hidden
    comment.save(update_fields=["is_hidden"])

    state = "hidden" if comment.is_hidden else "visible again"
    messages.success(request, f"Comment is now {state}.")
    return _back_to_item(comment)

@login_required
@require_POST
def report_comment(request, pk):
    comment = get_object_or_404(Comment, pk=pk)

    if comment.user == request.user:
        messages.error(request, "You can't report your own comment.")
    else:
        _, created = Report.objects.get_or_create(comment=comment, reporter=request.user)
        if created:
            messages.success(request, "Thanks, the comment has been reported")
        else:
            messages.info(request, "You have already reported this comment")

    return _back_to_item(comment)


@login_required
def reports_list(request):
    if not _can_moderate(request.user):
        raise PermissionDenied

    reports = Report.objects.select_related(
        "reporter", "comment__user", "comment__movie", "comment__tvshow"
    )
    return render(request, "reports.html", {"reports": reports})


def movie_statistics(request):
    movies = Movie.objects.all()

    genre = request.GET.get("genre", "")
    year = request.GET.get("year", "")
    min_rating = request.GET.get("min_rating", "")
    min_count = request.GET.get("min_count", "")

    if genre.isdigit():
        movies = movies.filter(genres__id=int(genre))

    if year.isdigit():
        movies = movies.filter(year=int(year))

    movies = movies.annotate(
        average_rating=Avg(
            "comments__rating",
            filter=Q(comments__is_hidden=False)
        ),
        rating_count=Count(
            "comments",
            filter=Q(
                comments__is_hidden=False,
                comments__rating__isnull=False
            )
        )
    ).filter(rating_count__gt=0)

    try:
        if min_rating:
            movies = movies.filter(
                average_rating__gte=float(min_rating)
            )
    except ValueError:
        pass

    if min_count.isdigit():
        movies = movies.filter(
            rating_count__gte=int(min_count)
        )

    movies = movies.order_by("-average_rating", "title")

    return render(request, "movie_statistics.html", {
        "movies": movies,
        "genres": Genre.objects.order_by("name"),
        "selected_genre": genre,
        "selected_year": year,
        "selected_rating": min_rating,
        "selected_count": min_count,
    })
    
@login_required
@require_POST
def edit_comment(request, pk):
    comment = get_object_or_404(
        Comment,
        pk=pk,
        user=request.user
    )

    form = CommentForm(request.POST, instance=comment)

    if form.is_valid():
        form.save()
        messages.success(request, "Review updated successfully.")
    else:
        messages.error(request, "Could not update review. Check your input.")

    if comment.movie_id:
        return redirect("movie_detail", pk=comment.movie_id)

    if comment.tvshow_id:
        return redirect("tvshow_detail", pk=comment.tvshow_id)

    return redirect("home")
