"""Прямые WSGI-тесты сервера без запуска сетевого порта."""

import io
import json
from wsgiref.util import setup_testing_defaults

from http_server import application

# При импорте http_server создаётся соединение с реальным файлом blog.sqlite.
# Поэтому тесты маршрутов с обращением к БД не изолированы: они используют
# общий файл и могут зависеть от его состояния. Для изоляции нужна фабрика
# create_application(repository), куда тесты передают InMemoryUsersRepository
# или SQLite-подключение к временной базе данных.


def make_wsgi_call(method: str, path: str) -> tuple[str, dict[str, str], dict[str, object]]:
    environ: dict[str, object] = {}
    setup_testing_defaults(environ)
    environ["REQUEST_METHOD"] = method
    environ["PATH_INFO"] = path
    environ["wsgi.input"] = io.BytesIO()
    environ["CONTENT_LENGTH"] = "0"

    captured: list[tuple[str, list[tuple[str, str]]]] = []

    def start_response(status: str, headers: list[tuple[str, str]]) -> None:
        captured.append((status, headers))

    content = b"".join(application(environ, start_response))
    status, headers = captured[0]
    return status, dict(headers), json.loads(content)


def test_unknown_route_returns_404() -> None:
    status, headers, payload = make_wsgi_call("GET", "/nothing")

    assert status == "404 Not Found"
    assert headers["Content-Type"] == "application/json; charset=utf-8"
    assert payload == {"success": False, "reason": "Route not found: GET /nothing"}


def test_existing_path_with_wrong_method_returns_405() -> None:
    status, headers, payload = make_wsgi_call("POST", "/users/show")

    assert status == "405 Method Not Allowed"
    assert headers["Allow"] == "GET"
    assert headers["Content-Type"] == "application/json; charset=utf-8"
    assert payload == {"success": False, "reason": "Method not allowed: POST /users/show"}


def test_unknown_path_remains_404_even_for_post() -> None:
    status, headers, payload = make_wsgi_call("POST", "/nothing")

    assert status == "404 Not Found"
    assert "Allow" not in headers
    assert payload == {"success": False, "reason": "Route not found: POST /nothing"}
