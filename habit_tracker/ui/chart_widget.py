from PySide6.QtCharts import (
    QBarCategoryAxis, QBarSeries, QBarSet, QChart, QChartView, QValueAxis,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import QVBoxLayout, QWidget


class ActivityChart(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        self._bar_set = QBarSet("Выполнено")
        self._bar_set.setColor(QColor("#2E86DE"))

        self._series = QBarSeries()
        self._series.append(self._bar_set)

        self._chart = QChart()
        self._chart.addSeries(self._series)
        self._chart.setTitle("Активность: выберите привычку")
        self._chart.legend().hide()

        self._axis_x = QBarCategoryAxis()
        self._chart.addAxis(self._axis_x, Qt.AlignmentFlag.AlignBottom)
        self._series.attachAxis(self._axis_x)

        self._axis_y = QValueAxis()
        self._axis_y.setRange(0, 1)
        self._axis_y.setTickCount(3)
        self._axis_y.setLabelFormat("%d")
        self._axis_y.setTitleText("Выполнено")
        self._chart.addAxis(self._axis_y, Qt.AlignmentFlag.AlignLeft)
        self._series.attachAxis(self._axis_y)

        self._view = QChartView(self._chart)
        self._view.setRenderHint(QPainter.RenderHint.Antialiasing)
        self._view.setMinimumHeight(340)

        layout = QVBoxLayout(self)
        layout.addWidget(self._view)

    def show_placeholder(self, message: str = "Выберите привычку в таблице") -> None:
        self._chart.setTitle(message)
        self._bar_set.remove(0, self._bar_set.count())
        self._axis_x.setCategories([])

    def set_data(self, habit_name: str, days: list[tuple]) -> None:
        """days: список кортежей (date, bool)."""
        self._chart.setTitle(f"Активность: {habit_name}")
        self._bar_set.remove(0, self._bar_set.count())
        labels = []
        for day, done in days:
            self._bar_set.append(1.0 if done else 0.0)
            labels.append(day.strftime("%d.%m"))
        self._axis_x.setCategories(labels)