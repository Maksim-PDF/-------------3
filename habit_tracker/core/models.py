from dataclasses import dataclass, field
from datetime import date, timedelta
import uuid


@dataclass
class Habit:
    name: str
    target_per_week: int
    id: str = field(default_factory=lambda: uuid.uuid4().hex)
    completions: list[date] = field(default_factory=list)

    def is_completed_on(self, day: date) -> bool:
        return day in self.completions

    def add_completion(self, day: date) -> None:
        if day not in self.completions:
            self.completions.append(day)
            self.completions.sort()

    def current_streak(self, today: date | None = None) -> int:
        """Серия подряд идущих дней. Если сегодня ещё не отмечено — считаем от вчера."""
        today = today or date.today()
        day = today if today in self.completions else today - timedelta(days=1)
        streak = 0
        while day in self.completions:
            streak += 1
            day -= timedelta(days=1)
        return streak

    def completions_last_7_days(self, today: date | None = None) -> list[bool]:
        today = today or date.today()
        return [(today - timedelta(days=6 - i)) in self.completions for i in range(7)]

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "target_per_week": self.target_per_week,
            "completions": [d.isoformat() for d in self.completions],
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Habit":
        return cls(
            name=d["name"],
            target_per_week=int(d["target_per_week"]),
            id=d.get("id") or uuid.uuid4().hex,
            completions=[date.fromisoformat(s) for s in d.get("completions", [])],
        )