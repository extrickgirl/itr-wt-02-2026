"""Проверки HTTP-действия удаления пользователя."""

import json

from blog.http.actions.users.delete_user import DeleteUser
from blog.http.actions.users.find_by_username import FindByUsername
from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.user import User
from blog.uuid import UUID
from tests.http.helpers import make_request


def make_repository() -> InMemoryUsersRepository:
    repository = InMemoryUsersRepository()
    repository.save(User(UUID.random(), "ivan", Name("Иван", "Иванов")))
    return repository


def test_it_deletes_existing_user() -> None:
    repository = make_repository()
    action = DeleteUser(repository)

    response = action.handle(make_request("DELETE", "/users/delete", query="username=ivan"))

    assert response.status == 200
    assert json.loads(response.body()) == {"success": True, "data": {}}
    show_response = FindByUsername(repository).handle(
        make_request("GET", "/users/show", query="username=ivan")
    )
    assert show_response.status == 404
    assert json.loads(show_response.body()) == {"success": False, "reason": "User not found: ivan"}


def test_it_returns_404_for_missing_user_and_repeated_deletion() -> None:
    repository = make_repository()
    action = DeleteUser(repository)
    request = make_request("DELETE", "/users/delete", query="username=ivan")
    assert action.handle(request).status == 200

    response = action.handle(request)

    assert response.status == 404
    assert json.loads(response.body()) == {"success": False, "reason": "User not found: ivan"}


def test_it_returns_400_without_username() -> None:
    response = DeleteUser(make_repository()).handle(make_request("DELETE", "/users/delete"))

    assert response.status == 400
    assert json.loads(response.body()) == {
        "success": False,
        "reason": "No such query param in the request: username",
    }
