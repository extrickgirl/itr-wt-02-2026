"""Проверки удаления в обоих вариантах репозитория."""

import sqlite3

import pytest

from blog.exceptions import UserNotFoundException
from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.repositories.users.sqlite import SqliteUsersRepository
from blog.user import User
from blog.uuid import UUID
from init_db import create_schema


def test_in_memory_delete() -> None:
    repository = InMemoryUsersRepository()
    user = User(UUID.random(), "ivan", Name("Иван", "Иванов"))
    repository.save(user)
    repository.delete(user.uuid)
    with pytest.raises(UserNotFoundException):
        repository.get_by_username("ivan")
    with pytest.raises(UserNotFoundException):
        repository.delete(user.uuid)


def test_sqlite_delete() -> None:
    with sqlite3.connect(":memory:") as connection:
        create_schema(connection)
        repository = SqliteUsersRepository(connection)
        user = User(UUID.random(), "ivan", Name("Иван", "Иванов"))
        repository.save(user)
        repository.delete(user.uuid)
        with pytest.raises(UserNotFoundException):
            repository.get_by_username("ivan")
        with pytest.raises(UserNotFoundException):
            repository.delete(user.uuid)
