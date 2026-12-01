import logging
from datetime import date, datetime
from PySide6.QtWidgets import QDateEdit
from PySide6.QtCore import QDate
from PySide6.QtCore import Qt, Slot, Signal, QObject
from PySide6.QtGui import QAction, QColor, QKeySequence
from PySide6.QtWidgets import (
    QHBoxLayout, QHeaderView, QLabel, QLineEdit, QMainWindow,
    QMessageBox, QPushButton, QSpinBox, QSplitter, QTableWidget,
    QTableWidgetItem, QTextEdit, QVBoxLayout, QWidget,
)

from core.exceptions import HabitTrackerError
from core.service import HabitService
from ui.chart_widget import ActivityChart

log = logging.getLogger(__name__)
class MainWindow(QMainWindow):
    def __init__(self, service: HabitService):
        super().__init__()
        self._service = service
        self.setWindowTitle("Habit Tracker — Трекер привычек")
        self.resize(1120, 720)

        self._build_menu()
        self._build_ui()
        self._refresh_all()
        self._log("Приложение запущено")

    # меню
    def _build_menu(self) -> None:
        menu_bar = self.menuBar()
        file_menu = menu_bar.addMenu("Файл")
        exit_action = QAction("Выход", self)
        exit_action.setShortcut(QKeySequence("Ctrl+Q"))
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        help_menu = menu_bar.addMenu("Справка")
        about_action = QAction("О программе", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)

    # UI
    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)

        root.addWidget(QLabel("<h2>Трекер привычек</h2>"))

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(
            ["Привычка", "Цель, раз/нед", "Сегодня", "Серия, дней", "Прогресс (7 дн.)"]
        )
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.itemSelectionChanged.connect(self._on_selection_changed)

        form_row = QHBoxLayout()
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Название привычки (например, «Зарядка»)")
        self.name_edit.returnPressed.connect(self._on_add)
        self.target_spin = QSpinBox()
        self.target_spin.setRange(1, 7)
        self.target_spin.setValue(7)
        self.target_spin.setToolTip("Сколько раз в неделю вы обязуетесь выполнять привычку (1–7)")
        self.add_button = QPushButton("Добавить")
        self.add_button.clicked.connect(self._on_add)

        form_row.addWidget(QLabel("Название:"))
        form_row.addWidget(self.name_edit, 2)
        form_row.addWidget(QLabel("Цель, раз/нед:"))
        form_row.addWidget(self.target_spin)
        form_row.addWidget(self.add_button)

        actions_row = QHBoxLayout()
        self.complete_button = QPushButton("Отметить выполненной сегодня")
        self.complete_button.clicked.connect(self._on_complete)
        self.delete_button = QPushButton("Удалить")
        self.delete_button.clicked.connect(self._on_delete)
        actions_row.addWidget(self.complete_button)
        actions_row.addWidget(self.delete_button)
        actions_row.addStretch()

        actions_row = QHBoxLayout()
        # Добавляем календарь
        self.date_picker = QDateEdit()
        self.date_picker.setCalendarPopup(True)
        self.date_picker.setDate(QDate.currentDate())
        self.date_picker.setDisplayFormat("dd.MM.yyyy")
        
        self.complete_button = QPushButton("Отметить выбранным днём")
        self.complete_button.clicked.connect(self._on_complete)
        self.delete_button = QPushButton("Удалить")
        self.delete_button.clicked.connect(self._on_delete)
        
        actions_row.addWidget(QLabel("Дата:"))
        actions_row.addWidget(self.date_picker)
        actions_row.addWidget(self.complete_button)
        actions_row.addWidget(self.delete_button)
        actions_row.addStretch()

        self.log_view = QTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setMaximumHeight(140)
        log_box = QVBoxLayout()
        log_box.addWidget(QLabel("<b>Журнал активности</b>"))
        log_box.addWidget(self.log_view)

        self.chart = ActivityChart()

        left = QVBoxLayout()
        left.addWidget(QLabel("<b>Привычки</b>"))
        left.addWidget(self.table)
        left.addLayout(form_row)
        left.addLayout(actions_row)
        left.addLayout(log_box)

        right = QVBoxLayout()
        right.addWidget(QLabel("<b>Активность выбранной привычки</b>"))
        right.addWidget(self.chart)

        left_w = QWidget(); left_w.setLayout(left)
        right_w = QWidget(); right_w.setLayout(right)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(left_w)
        splitter.addWidget(right_w)
        splitter.setSizes([680, 440])
        root.addWidget(splitter)

    # слоты
    @Slot()
    def _on_add(self) -> None:
        try:
            habit = self._service.add_habit(self.name_edit.text(), self.target_spin.value())
        except HabitTrackerError as exc:
            QMessageBox.warning(self, "Ошибка", str(exc))
            self._log(f"Ошибка добавления: {exc}")
            return
        self.name_edit.clear()
        self._refresh_all()
        self._log(f"Добавлена привычка: {habit.name}")

    @Slot()
    def _on_complete(self) -> None:
        habit_id = self._selected_habit_id()
        if not habit_id:
            return
        
        # Получаем дату из виджета QDateEdit
        qdate = self.date_picker.date()
        selected_date = date(qdate.year(), qdate.month(), qdate.day())
        
        try:
            habit = self._service.mark_completed(habit_id, day=selected_date)
        except HabitTrackerError as exc:
            QMessageBox.warning(self, "Ошибка", str(exc))
            self._log(f"Ошибка отметки: {exc}")
            return
        self._refresh_all()
        self._log(f"Отмечено: {habit.name} за {selected_date}")

    @Slot()
    def _on_delete(self) -> None:
        habit_id = self._selected_habit_id()
        if not habit_id:
            return
        ans = QMessageBox.question(self, "Подтверждение", "Удалить выбранную привычку?")
        if ans != QMessageBox.StandardButton.Yes:
            return
        try:
            self._service.delete_habit(habit_id)
        except HabitTrackerError as exc:
            QMessageBox.warning(self, "Ошибка", str(exc))
            self._log(f"Ошибка удаления: {exc}")
            return
        self._refresh_all()
        self._log("Привычка удалена")

    @Slot()
    def _on_selection_changed(self) -> None:
        self._update_buttons_state()
        habit_id = self._selected_habit_id()
        if not habit_id:
            self.chart.show_placeholder()
            return
        habit = next((h for h in self._service.list_habits() if h.id == habit_id), None)
        if habit is None:
            self.chart.show_placeholder()
            return
        days = self._service.habit_last_days(habit_id, n=14)
        self.chart.set_data(habit.name, days)

    def _show_about(self) -> None:
        QMessageBox.information(
            self, "О программе",
            "Habit Tracker — лабораторная работа №3.\n"
            "Вариант 4: приложение для трекинга привычек.\n"
            "Уровень: Medium (PostgreSQL + pytest).",
        )

    # helpers
    def _selected_habit_id(self) -> str | None:
        row = self.table.currentRow()
        if row < 0:
            return None
        item = self.table.item(row, 0)
        return item.data(Qt.ItemDataRole.UserRole) if item else None

    def _update_buttons_state(self) -> None:
        has = self._selected_habit_id() is not None
        self.complete_button.setEnabled(has)
        self.delete_button.setEnabled(has)

    def _refresh_all(self) -> None:
        selected = self._selected_habit_id()
        self._refresh_table(selected)
        self._on_selection_changed()

    def _refresh_table(self, selected_id: str | None = None) -> None:
        habits = self._service.list_habits()
        today = date.today()
        self.table.blockSignals(True)
        self.table.setRowCount(len(habits))
        for row, h in enumerate(habits):
            name_item = QTableWidgetItem(h.name)
            name_item.setData(Qt.ItemDataRole.UserRole, h.id)
            self.table.setItem(row, 0, name_item)
            self.table.setItem(row, 1, QTableWidgetItem(str(h.target_per_week)))
            self.table.setItem(row, 2, QTableWidgetItem("✓" if h.is_completed_on(today) else "—"))
            self.table.setItem(row, 3, QTableWidgetItem(str(h.current_streak(today))))
            done7 = sum(h.completions_last_7_days(today))
            progress_item = QTableWidgetItem(f"{done7}/{h.target_per_week}")
            if done7 >= h.target_per_week:
                progress_item.setBackground(QColor("#C8E6C9"))
            self.table.setItem(row, 4, progress_item)
        self.table.blockSignals(False)

        # восстановить выделение
        target_row = -1
        if selected_id:
            for r in range(self.table.rowCount()):
                it = self.table.item(r, 0)
                if it and it.data(Qt.ItemDataRole.UserRole) == selected_id:
                    target_row = r
                    break
        if target_row < 0 and self.table.rowCount() > 0:
            target_row = 0
        if target_row >= 0:
            self.table.selectRow(target_row)

    def _log(self, message: str) -> None:
        ts = datetime.now().strftime("%H:%M:%S")
        self.log_view.append(f"[{ts}] {message}")