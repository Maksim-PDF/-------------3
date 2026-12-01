from datetime import date, timedelta

import pytest

from core.exceptions import HabitNotFoundError, HabitValidationError
from core.service import HabitService

# добавление
def test_add_habit(service):
    h = service.add_habit("Зарядка", 7)
    assert h.name == "Зарядка"
    assert h.target_per_week == 7
    assert len(service.list_habits()) == 1


def test_add_empty_name(service):
    with pytest.raises(HabitValidationError) as exc:
        service.add_habit("   ", 7)
    assert exc.value.field == "name"


def test_add_too_long_name(service):
    with pytest.raises(HabitValidationError) as exc:
        service.add_habit("A" * 61, 7)
    assert exc.value.field == "name"


@pytest.mark.parametrize("bad_target", [0, 8, -1, 100])
def test_add_bad_target(service, bad_target):
    with pytest.raises(HabitValidationError) as exc:
        service.add_habit("Зарядка", bad_target)
    assert exc.value.field == "target_per_week"


def test_add_duplicate_case_insensitive(service):
    service.add_habit("Зарядка", 7)
    with pytest.raises(HabitValidationError) as exc:
        service.add_habit("ЗАРЯДКА", 5)
    assert exc.value.field == "name"


# отметка
def test_mark_completed(service):
    h = service.add_habit("Зарядка", 7)
    service.mark_completed(h.id, day=date(2024, 6, 1))
    assert service.list_habits()[0].is_completed_on(date(2024, 6, 1))


def test_mark_completed_twice(service):
    h = service.add_habit("Зарядка", 7)
    service.mark_completed(h.id, day=date(2024, 6, 1))
    with pytest.raises(HabitValidationError):
        service.mark_completed(h.id, day=date(2024, 6, 1))


def test_mark_unknown(service):
    with pytest.raises(HabitNotFoundError):
        service.mark_completed("no-such-id")


# серия
def test_streak_counts_consecutive(service):
    h = service.add_habit("Зарядка", 7)
    today = date(2024, 6, 10)
    for delta in range(3):
        service.mark_completed(h.id, day=today - timedelta(days=delta))
    assert service.list_habits()[0].current_streak(today) == 3


def test_streak_broken_by_gap(service):
    h = service.add_habit("Зарядка", 7)
    today = date(2024, 6, 10)
    service.mark_completed(h.id, day=today)
    service.mark_completed(h.id, day=today - timedelta(days=2))
    assert service.list_habits()[0].current_streak(today) == 1


# удаление
def test_delete(service):
    h = service.add_habit("Зарядка", 7)
    service.delete_habit(h.id)
    assert service.list_habits() == []


def test_delete_unknown(service):
    with pytest.raises(HabitNotFoundError):
        service.delete_habit("no-such-id")


# данные для графика
def test_habit_last_days(service):
    h = service.add_habit("Зарядка", 7)
    today = date.today()
    service.mark_completed(h.id, day=today)
    days = service.habit_last_days(h.id, n=14)
    assert len(days) == 14
    assert days[-1] == (today, True)
    assert days[-2][1] is False  # вчера не отмечено


# персистентность через БД
def test_persistence_roundtrip(session_factory):
    from data.sql_repository import SqlHabitRepository

    s1 = HabitService(SqlHabitRepository(session_factory))
    h = s1.add_habit("Чтение", 5)
    s1.mark_completed(h.id, day=date(2024, 5, 1))
    s1.mark_completed(h.id, day=date(2024, 5, 2))

    s2 = HabitService(SqlHabitRepository(session_factory))
    loaded = s2.list_habits()
    assert len(loaded) == 1
    assert loaded[0].name == "Чтение"
    assert loaded[0].target_per_week == 5
    assert loaded[0].is_completed_on(date(2024, 5, 1))
    assert loaded[0].is_completed_on(date(2024, 5, 2))


def test_delete_persists(session_factory):
    from data.sql_repository import SqlHabitRepository

    s1 = HabitService(SqlHabitRepository(session_factory))
    h = s1.add_habit("Вода", 7)
    s1.delete_habit(h.id)

    s2 = HabitService(SqlHabitRepository(session_factory))
    assert s2.list_habits() == []