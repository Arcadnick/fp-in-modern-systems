"""Запросы к спискам произведений: сортировка, подбор, сравнение и статистика."""

import functools
import operator
from typing import NamedTuple

from filmoteka.cinematography import Cartoon, Film, Serial
from filmoteka.exceptions import IdenticalMoviesException
from filmoteka.generic import average, group_by, max_by, sorted_by
from filmoteka.rules import split_genres

# Тип произведения, как его вводит пользователь -> класс
KINDS = {"film": Film, "cartoon": Cartoon, "serial": Serial}


class Comparison(NamedTuple):
    """Итог сравнения двух произведений; при равных рейтингах better и worse — в порядке выбора."""
    better: object
    worse: object
    equal: bool


class Statistics(NamedTuple):
    by_genre: dict      # жанр -> средний рейтинг, жанры по алфавиту
    top: list           # лучшие по рейтингу
    most_viewed: object  # самое просматриваемое или None
    total_views: int
    viewer_count: int


def by_rating(item):
    return item.rating


def by_title_and_year(item):
    """Порядок «по названию»: при одинаковом названии — по году выхода."""
    return item.title, item.release


def identity(film):
    """Ключ для поиска дубликатов: тип и все поля из FIELDS."""
    return (type(film).__name__,) + tuple(getattr(film, name) for name in film.FIELDS)


def sorted_by_name(items):
    return sorted_by(items, by_title_and_year)


def sorted_by_rating(items):
    return sorted_by(items, by_rating)


def top_by_rating(items, count):
    return sorted_by(items, by_rating, reverse=True)[:count]


def better_of(first, second):
    """Произведение с бо́льшим рейтингом или None, если рейтинги равны."""
    if first.rating == second.rating:
        return None
    return first if first.rating > second.rating else second


def compare_films(first, second):
    if first is second:
        raise IdenticalMoviesException()
    better = better_of(first, second)
    if better is None:
        return Comparison(first, second, equal=True)
    return Comparison(better, second if better is first else first, equal=False)


def is_kind(film, kind):
    """Точный тип произведения: мультсериал — не мультфильм."""
    return type(film) is KINDS[kind.lower()]


def is_known_kind(kind):
    return kind.lower() in KINDS


# --- Жанры и рекомендации ---

def has_favorite_genre(film, favorite_genres):
    return any(genre in favorite_genres for genre in split_genres(film.genre))


def genre_matches(film, query):
    return query.lower() in film.genre.lower()


def recommendations(films, favorite_genres, watched_titles, count):
    """Непросмотренные произведения любимых жанров, лучшие по рейтингу."""
    candidates = [film for film in films
                  if film.title not in watched_titles and has_favorite_genre(film, favorite_genres)]
    return top_by_rating(candidates, count)


# --- Статистика каталога ---

def film_genres(film):
    return split_genres(film.genre)


def genre_average(group):
    genre, films = group
    return genre, average(list(map(by_rating, films)))


def average_rating_by_genre(films):
    groups = group_by(films, film_genres)
    ordered = sorted(groups.items())
    averages = map(genre_average, ordered)
    return dict(averages)


def total_views(films):
    counts = map(view_count, films)
    return functools.reduce(operator.add, counts, 0)


def has_views(film):
    return film.views > 0


def view_count(film):
    return film.views


def most_viewed(films):
    watched = filter(has_views, films)
    return max_by(watched, view_count)


def statistics(films, viewer_count, top):
    """Средний рейтинг по жанрам, топ по рейтингу и просмотры."""
    return Statistics(
        by_genre=average_rating_by_genre(films),
        top=top_by_rating(films, top),
        most_viewed=most_viewed(films),
        total_views=total_views(films),
        viewer_count=viewer_count,
    )
