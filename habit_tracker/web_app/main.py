import logging
import os
from datetime import date
from fastapi import FastAPI, Request, Form, Depends, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
import json
from data.db import init_engine
from data.orm import HabitORM, CompletionORM
from datetime import datetime
from core.service import HabitService
from data.sql_repository import SqlHabitRepository
from datetime import date, timedelta
# Инициализация БД
session_factory = init_engine()
templates = Jinja2Templates(directory="web_app/templates")

app = FastAPI(title="Habit Tracker Web")

# Зависимость для получения сессии БД и Сервиса
def get_service():
    repo = SqlHabitRepository(session_factory)
    return HabitService(repo)

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler("web_app.log", encoding="utf-8"),
        logging.StreamHandler()  # Вывод в консоль Docker
    ]
)
log = logging.getLogger("web_app")

@app.get("/", response_class=HTMLResponse)
def index(request: Request, service: HabitService = Depends(get_service)):
    habits = service.list_habits()
    today = date.today()
    
    # Подготавливаем данные для таблицы
    habits_data = []
    for h in habits:
        done7 = sum(h.completions_last_7_days(today))
        habits_data.append({
            "id": h.id,
            "name": h.name,
            "target": h.target_per_week,
            "today": h.is_completed_on(today),
            "streak": h.current_streak(today),
            "progress": done7,
        })
        
    # Подготавливаем данные для графика (за последние 7 дней)
    chart_labels = []
    chart_data = []
    
    for i in range(6, -1, -1):  # от 6 дней назад до сегодня
        d = today - timedelta(days=i)
        chart_labels.append(d.strftime("%d.%m"))
        
        # Считаем, сколько привычек выполнено в этот день
        if len(habits) > 0:
            done_count = sum(1 for h in habits if h.is_completed_on(d))
            percent = round((done_count / len(habits)) * 100)
        else:
            percent = 0
        chart_data.append(percent)

    return templates.TemplateResponse(
        request=request, 
        name="index.html", 
        context={
            "habits": habits_data, 
            "today": today,
            "chart_labels_json": json.dumps(chart_labels),
            "chart_data_json": json.dumps(chart_data) 
        }
    )

@app.post("/add")
def add_habit(name: str = Form(...), target: int = Form(...), service: HabitService = Depends(get_service)):
    try:
        habit = service.add_habit(name, target) 
        log.info(f"Добавлена новая привычка: '{habit.name}' (цель: {target}/нед)") 
    except Exception as e:
        print(f"Ошибка: {e}")
    return RedirectResponse(url="/", status_code=303)

@app.post("/complete/{habit_id}")
def complete_habit(habit_id: str, day: str = Form(...), service: HabitService = Depends(get_service)):
    try:
        parsed_date = datetime.strptime(day, "%Y-%m-%d").date()
        habit = service.mark_completed(habit_id, day=parsed_date) 
        log.info(f"Отмечена привычка '{habit.name}' за {parsed_date}") 
    except Exception as e:
        log.error(f"Не удалось отметить привычку: {e}")
    return RedirectResponse(url="/", status_code=303)

@app.post("/delete/{habit_id}")
def delete_habit(habit_id: str, service: HabitService = Depends(get_service)):
    try:
        service.delete_habit(habit_id)
        log.info(f"Удалена привычка с ID: {habit_id}")
    except Exception as e:
        log.error(f"Ошибка удаления: {e}")
    return RedirectResponse(url="/", status_code=303)