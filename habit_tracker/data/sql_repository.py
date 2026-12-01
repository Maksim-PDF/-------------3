import logging

from core.exceptions import RepositoryError
from core.models import Habit
from data.orm import CompletionORM, HabitORM

log = logging.getLogger(__name__)


class SqlHabitRepository:
    def __init__(self, session_factory):
        self._session_factory = session_factory

    def load(self) -> list[Habit]:
        try:
            with self._session_factory() as session:
                rows = session.query(HabitORM).all()
                return [self._to_domain(r) for r in rows]
        except Exception as exc:
            raise RepositoryError(f"Ошибка чтения из БД: {exc}") from exc

    def save(self, habits: list[Habit]) -> None:
        try:
            with self._session_factory() as session:
                existing_ids = {row[0] for row in session.query(HabitORM.id).all()}
                incoming_ids = {h.id for h in habits}

                # 1. Удаляем привычки, которых больше нет
                for hid in existing_ids - incoming_ids:
                    orm = session.get(HabitORM, hid)
                    if orm:
                        session.delete(orm)

                # 2. Обновляем существующие и добавляем новые
                for habit in habits:
                    orm = session.get(HabitORM, habit.id)
                    if orm is None:
                        orm = HabitORM(id=habit.id)
                        session.add(orm)
                    
                    orm.name = habit.name
                    orm.target_per_week = habit.target_per_week

                    orm.completions.clear()
                    session.flush() 
                    
                    for day in habit.completions:
                        orm.completions.append(CompletionORM(day=day))

                session.commit()
        except Exception as exc:
            raise RepositoryError(f"Ошибка записи в БД: {exc}") from exc

    @staticmethod
    def _to_domain(orm: HabitORM) -> Habit:
        return Habit(
            id=orm.id,
            name=orm.name,
            target_per_week=orm.target_per_week,
            completions=[c.day for c in orm.completions],
        )