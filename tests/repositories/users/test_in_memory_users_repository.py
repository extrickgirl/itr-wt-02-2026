"""Тесты репозитория пользователей в памяти."""

import pytest

from blog.exceptions import UserNotFoundException
from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.user import User
from blog.uuid import UUID


def make_user(username: str = "ivan") -> User:
    return User(UUID.random(), username, Name("Иван", "Иванов"))


def test_it_saves_and_finds_user_by_uuid() -> None:
    # Arrange
    repository = InMemoryUsersRepository()
    user = make_user()

    # Act
    repository.save(user)
    result = repository.get(user.uuid)

    # Assert
    assert result == user


def test_it_finds_user_by_username() -> None:
    # Arrange
    repository = InMemoryUsersRepository()
    user = make_user("petr")
    repository.save(user)

    # Act
    result = repository.get_by_username("petr")

    # Assert
    assert result == user


def test_it_throws_when_uuid_is_missing() -> None:
    # Arrange
    repository = InMemoryUsersRepository()
    missing_uuid = UUID.random()

    # Act / Assert
    # В UUID и сообщении нет специальных символов регулярных выражений,
    # поэтому match можно использовать без экранирования.
    with pytest.raises(UserNotFoundException, match=f"User not found: {missing_uuid}"):
        repository.get(missing_uuid)


def test_it_throws_when_username_is_missing() -> None:
    # Arrange
    repository = InMemoryUsersRepository()

    # Act / Assert
    with pytest.raises(UserNotFoundException, match="User not found: nobody"):
        repository.get_by_username("nobody")
