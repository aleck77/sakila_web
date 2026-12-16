"""
Модуль для работы с MySQL-базой данных sakila.
"""

import pymysql
from pymysql.cursors import DictCursor

from config import MYSQL_CONFIG
from catalog_queries import CatalogQueries


class MySQLConnector(CatalogQueries):
    """Класс-обёртка над соединением с MySQL (sakila)."""

    def __init__(self) -> None:
        self.connection: pymysql.Connection | None = None

    def connect(self) -> bool:
        """Устанавливает соединение с MySQL. Возвращает True при успехе."""
        try:
            self.connection = pymysql.connect(
                cursorclass=DictCursor,
                **MYSQL_CONFIG,
            )
            return True
        except pymysql.Error as exc:
            print(f"Ошибка подключения к MySQL: {exc}")
            self.connection = None
            return False

    def disconnect(self) -> None:
        """Закрывает соединение с MySQL."""
        if self.connection is not None:
            self.connection.close()
            self.connection = None

    def _cursor(self) -> DictCursor:
        if self.connection is None:
            raise RuntimeError("Соединение с MySQL не установлено.")
        return self.connection.cursor()
