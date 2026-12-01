# Habit Tracker — Трекер привычек

## Описание
Десктопное приложение на PySide6 для учёта ежедневных привычек.
Позволяет добавлять привычки, отмечать их выполнение, видеть серию
и график активности за последние 7 дней. Данные сохраняются в `habits.json`,
действия пишутся в `habit_tracker.log`.

## Стек
- Python 3.10+
- PySide6 (QtCharts)
- JSON-хранилище

## Установка и запуск
```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py