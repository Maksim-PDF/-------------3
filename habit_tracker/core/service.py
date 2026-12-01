import logging
from datetime import date, timedelta

from core.exceptions import HabitNotFoundError, HabitValidationError
from core.models import Habit

log = logging.getLogger(__name__)


class HabitService:
    def __init__(self, repository):
        self._repo = repository
        self._habits: list[Habit] = self._repo.load()
        log.info("Загружено привычек: %d", len(self._habits))

    def list_habits(self) -> list[Habit]:
        return list(self._habits)

    def add_habit(self, name: str, target_per_week: int) -> Habit:
        name = name.strip()
        if not name:
            raise HabitValidationError("name", "Название не может быть пустым")
        if len(name) > 60:
            raise HabitValidationError("name", "Слишком длинное название (макс. 60)")
        if not 1 <= target_per_week <= 7:
            raise HabitValidationError("target_per_week", "Цель: от 1 до 7 раз в неделю")
        if any(h.name.lower() == name.lower() for h in self._habits):
            raise HabitValidationError("name", "Привычка с таким названием уже есть")

        habit = Habit(name=name, target_per_week=target_per_week)
        self._habits.append(habit)
        self._persist()
        log.info("Добавлена привычка '%s' (цель: %d/нед)", name, target_per_week)
        return habit

    def delete_habit(self, habit_id: str) -> None:
        habit = self._find(habit_id)
        self._habits.remove(habit)
        self._persist()
        log.info("Удалена привычка '%s'", habit.name)

    def mark_completed(self, habit_id: str, day: date | None = None) -> Habit:
        habit = self._find(habit_id)
        day = day or date.today()
        if habit.is_completed_on(day):
            raise HabitValidationError("completion", f"'{habit.name}' уже отмечена на {day}")
        habit.add_completion(day)
        self._persist()
        log.info("Отмечено выполнение '%s' за %s", habit.name, day)
        return habit

    def habit_last_days(self, habit_id: str, n: int = 14) -> list[tuple[date, bool]]:
        """Список (дата, выполнено?) за последние n дней (от старого к новому)."""
        habit = self._find(habit_id)
        today = date.today()
        return [
            (today - timedelta(days=n - 1 - i),
             habit.is_completed_on(today - timedelta(days=n - 1 - i)))
            for i in range(n)
        ]

    def week_progress(self, habit_id: str) -> tuple[int, int]:
        """(сколько раз выполнено за 7 дней, недельная цель)."""
        habit = self._find(habit_id)
        return sum(habit.completions_last_7_days()), habit.target_per_week

    def _find(self, habit_id: str) -> Habit:
        for h in self._habits:
            if h.id == habit_id:
                return h
        raise HabitNotFoundError(f"Привычка с id={habit_id} не найдена")

    def _persist(self) -> None:
        self._repo.save(self._habits)