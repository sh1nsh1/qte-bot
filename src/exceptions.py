from asyncpg import PostgresError


class AppException(Exception):
    def __init__(self, message: str):
        super().__init__(message)


class DatabaseException(AppException):
    def __init__(self, message: str, inner_ex: PostgresError):
        self.inner_ex = inner_ex
        super().__init__(message)


class BotException(AppException):
    def __init__(self, message: str, telegram_message: str):
        self.telegram_message = telegram_message
        super().__init__(message)


class UserNotFoundException(AppException):
    def __init__(self, message: str, username: str):
        self.username = username
        super().__init__(message)
