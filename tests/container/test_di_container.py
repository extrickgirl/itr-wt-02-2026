import sqlite3

import pytest

from blog.container.di_container import DIContainer
from blog.container.fixtures import (
    A,
    OptionalA,
    SomeClassDependingOnAnother,
    SomeClassWithDefault,
    SomeClassWithoutAnnotation,
    SomeClassWithoutDependencies,
    SomeClassWithParameter,
    SomeClassWithStringAnnotation,
)
from blog.exceptions import NotFoundException
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.repositories.users.interface import UsersRepository
from blog.repositories.users.sqlite import SqliteUsersRepository


def test_it_throws_an_exception_if_cannot_resolve_type() -> None:
    container = DIContainer()

    with pytest.raises(
        NotFoundException,
        match="Cannot resolve type: blog.repositories.users.interface.UsersRepository",
    ):
        container.get(UsersRepository)


def test_it_does_not_resolve_builtin_types() -> None:
    container = DIContainer()

    with pytest.raises(NotFoundException, match="Cannot resolve type: builtins.int"):
        container.get(SomeClassWithParameter)


def test_it_resolves_class_without_dependencies() -> None:
    container = DIContainer()

    assert isinstance(container.get(SomeClassWithoutDependencies), SomeClassWithoutDependencies)


def test_it_resolves_class_by_contract() -> None:
    container = DIContainer()
    container.bind(UsersRepository, InMemoryUsersRepository)

    assert isinstance(container.get(UsersRepository), InMemoryUsersRepository)


def test_it_returns_predefined_object() -> None:
    container = DIContainer()
    predefined = SomeClassWithParameter(12)
    container.bind(SomeClassWithParameter, predefined)

    assert container.get(SomeClassWithParameter) is predefined


def test_it_resolves_class_with_dependencies() -> None:
    container = DIContainer()
    value = 12
    container.bind(SomeClassWithParameter, SomeClassWithParameter(value))

    obj = container.get(SomeClassDependingOnAnother)

    assert isinstance(obj.one, SomeClassWithoutDependencies)
    assert obj.two.value == value


def test_it_resolves_string_annotations() -> None:
    container = DIContainer()

    obj = container.get(SomeClassWithStringAnnotation)

    assert isinstance(obj.dependency, SomeClassWithoutDependencies)


def test_it_uses_default_value_when_type_cannot_be_resolved() -> None:
    container = DIContainer()

    assert container.get(SomeClassWithDefault).value == 5


def test_it_reports_whether_it_has_type() -> None:
    container = DIContainer()

    assert container.has(SomeClassWithoutDependencies) is True
    assert container.has(UsersRepository) is False


def test_it_reports_circular_dependency_with_readable_chain() -> None:
    container = DIContainer()

    with pytest.raises(NotFoundException, match="Circular dependency: A -> B -> A"):
        container.get(A)


def test_it_cleans_resolution_stack_after_circular_dependency() -> None:
    container = DIContainer()

    with pytest.raises(NotFoundException, match="Circular dependency"):
        container.get(A)

    assert container.get(SomeClassWithoutDependencies) is not None
    assert container._resolving == []


def test_it_returns_false_for_circular_dependency_in_has() -> None:
    container = DIContainer()

    assert container.has(A) is False
    assert container.get(SomeClassWithoutDependencies) is not None


def test_it_reuses_singleton_instance() -> None:
    container = DIContainer()
    container.singleton(UsersRepository, InMemoryUsersRepository)

    assert container.get(UsersRepository) is container.get(UsersRepository)


def test_it_creates_new_instance_for_regular_binding() -> None:
    container = DIContainer()
    container.bind(UsersRepository, InMemoryUsersRepository)

    assert container.get(UsersRepository) is not container.get(UsersRepository)


def test_it_reports_true_for_bound_interface_in_has() -> None:
    container = DIContainer()
    container.bind(UsersRepository, InMemoryUsersRepository)

    # has действительно создаёт объект, а не только проверяет наличие привязки.
    assert container.has(UsersRepository) is True


def test_it_reports_false_for_unconstructable_binding_in_has() -> None:
    container = DIContainer()
    container.bind(UsersRepository, SomeClassWithoutAnnotation)

    # has действительно пытается создать объект, поэтому ошибка сборки даёт False.
    assert container.has(UsersRepository) is False


def test_it_uses_default_for_optional_circular_dependency() -> None:
    container = DIContainer()

    obj = container.get(OptionalA)
    assert obj.b is None


def test_it_reports_missing_sqlite_connection_as_not_found() -> None:
    container = DIContainer()

    with pytest.raises(NotFoundException, match=r"sqlite3\.Connection"):
        container.get(SqliteUsersRepository)


def test_it_accepts_bound_sqlite_connection() -> None:
    container = DIContainer()
    connection = sqlite3.connect(":memory:")
    try:
        container.bind(sqlite3.Connection, connection)
        assert container.get(SqliteUsersRepository)._connection is connection
    finally:
        connection.close()
