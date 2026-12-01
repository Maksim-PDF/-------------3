class HabitTrackerError(Exception):
    """Базовое исключение приложения."""


class HabitValidationError(HabitTrackerError):
    def __init__(self, field: str, message: str):
        self.field = field
        self.message = message
        super().__init__(f"{field}: {message}")


class HabitNotFoundError(HabitTrackerError):
    pass


class RepositoryError(HabitTrackerError):
    pass