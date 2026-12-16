"""
Movie search: keyword search with relevance scoring and filters.

Relevance score
---------------
The query is split into keywords (lower case, at least 2 characters,
common words like "the" are skipped, at most MAX_KEYWORDS). For every keyword a movie gets points:

    keyword in title             +3
    keyword in a genre name      +2
    keyword in a person's name   +2  (cast and crew)
    keyword in overview          +1

Bonus for the whole query (phrase):

    title equals the query       +10
    title starts with the query  +5

Match percentage = keywords found anywhere / all keywords * 100.
Only movies that match at least one keyword are returned.
"""

import re

from django.db.models import Case, Exists, F, IntegerField, OuterRef, Q, Value, When

from ..models import Zanras, AsmensVaidmuo

MAX_KEYWORDS = 6

# Common words that would match almost every overview.
STOP_WORDS = {
    "the", "an", "and", "or", "of", "in", "on", "at", "to", "for", "with",
    "is", "are", "it", "its", "by", "from", "as", "be", "this", "that",
}

WEIGHT_TITLE = 3
WEIGHT_GENRE = 2
WEIGHT_PERSON = 2
WEIGHT_OVERVIEW = 1
BONUS_EXACT_TITLE = 10
BONUS_TITLE_PREFIX = 5

SORT_OPTIONS = {
    "relevance": "Relevance",
    "rating": "Rating (highest first)",
    "newest": "Year (newest first)",
    "oldest": "Year (oldest first)",
    "title": "Title (A-Z)",
}


def split_keywords(query):
    """'The Dark  knight!' -> ['dark', 'knight']"""
    words = re.findall(r"\w+", query.lower())
    keywords = []
    for word in words:
        if len(word) >= 2 and word not in STOP_WORDS and word not in keywords:
            keywords.append(word)
    return keywords[:MAX_KEYWORDS]


def _points(condition, points):
    return Case(When(condition, then=Value(points)), default=Value(0), output_field=IntegerField())


def search_movies(movies, query):
    """
    Annotate movies with `relevance`, `matched_keywords`, `keyword_count`
    and `match_percent`, and keep only movies matching at least one keyword.
    Returns (queryset, keywords).
    """
    keywords = split_keywords(query)
    if not keywords:
        return movies, []

    relevance = Value(0, output_field=IntegerField())
    matched = Value(0, output_field=IntegerField())

    for word in keywords:
        in_title = Q(title__icontains=word)
        in_overview = Q(overview__icontains=word)
        in_genre = Exists(Zanras.objects.filter(filmas=OuterRef("pk"), name__icontains=word))
        in_person = Exists(AsmensVaidmuo.objects.filter(
            Q(person__first_name__icontains=word) | Q(person__last_name__icontains=word),
            movie=OuterRef("pk"),
        ))

        relevance = (
            relevance
            + _points(in_title, WEIGHT_TITLE)
            + _points(in_genre, WEIGHT_GENRE)
            + _points(in_person, WEIGHT_PERSON)
            + _points(in_overview, WEIGHT_OVERVIEW)
        )
        found_anywhere = Case(
            When(in_title, then=Value(1)),
            When(in_overview, then=Value(1)),
            When(in_genre, then=Value(1)),
            When(in_person, then=Value(1)),
            default=Value(0),
            output_field=IntegerField(),
        )
        matched = matched + found_anywhere

    phrase = query.strip()
    relevance = (
        relevance
        + _points(Q(title__iexact=phrase), BONUS_EXACT_TITLE)
        + _points(Q(title__istartswith=phrase), BONUS_TITLE_PREFIX)
    )

    count = len(keywords)
    movies = movies.annotate(
        relevance=relevance,
        matched_keywords=matched,
        keyword_count=Value(count, output_field=IntegerField()),
    ).filter(matched_keywords__gt=0)
    movies = movies.annotate(match_percent=matched * 100 / count)
    return movies, keywords


def apply_filters(movies, params):
    """
    Filters from GET parameters. Invalid values are ignored.
    Returns (queryset, cleaned_values) so the form can show what was used.
    """
    cleaned = {"genre": "", "year_from": "", "year_to": "", "min_rating": ""}

    genre = params.get("genre", "")
    if genre.isdigit():
        movies = movies.filter(genres__id=int(genre))
        cleaned["genre"] = genre

    for name, lookup in (("year_from", "release_date__year__gte"), ("year_to", "release_date__year__lte")):
        value = params.get(name, "").strip()
        if value.isdigit():
            movies = movies.filter(**{lookup: int(value)})
            cleaned[name] = value

    min_rating = params.get("min_rating", "").strip()
    try:
        rating = float(min_rating.replace(",", "."))
        if 0 <= rating <= 10:
            movies = movies.filter(rating__gte=rating)
            cleaned["min_rating"] = min_rating
    except ValueError:
        pass

    return movies.distinct(), cleaned


def apply_sort(movies, sort, has_query):
    if sort not in SORT_OPTIONS:
        sort = "relevance" if has_query else "newest"
    if sort == "relevance" and not has_query:
        sort = "newest"

    rating_desc = F("rating").desc(nulls_last=True)
    order = {
        "relevance": [F("relevance").desc(), rating_desc, "title"],
        "rating": [rating_desc, "title"],
        "newest": [F("release_date").desc(nulls_last=True), "title"],
        "oldest": [F("release_date").asc(nulls_last=True), "title"],
        "title": ["title"],
    }[sort]
    return movies.order_by(*order), sort
