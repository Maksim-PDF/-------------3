import logging
import sys

from PySide6.QtWidgets import QApplication, QMessageBox
from core.service import HabitService
from data.db import init_engine
from data.sql_repository import SqlHabitRepository
from ui.main_window import MainWindow


def setup_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.FileHandler("habit_tracker.log", encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )

def main() -> None:
    setup_logging()
    app = QApplication(sys.argv)

    try:
        session_factory = init_engine()
    except Exception as exc:
        QMessageBox.critical(
            None, "Ошибка подключения к БД",
            f"Не удалось подключиться к PostgreSQL.\n\n{exc}\n\n"
        )
        sys.exit(1)

    repo = SqlHabitRepository(session_factory)
    service = HabitService(repo)
    window = MainWindow(service)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()