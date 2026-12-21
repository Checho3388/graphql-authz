from collections.abc import Callable
from typing import Any

from graphql import GraphQLResolveInfo

from graphql_authz.exceptions import PermissionInsufficientError
from graphql_authz.utils import info_to_path

ANONYMOUS = "*"

RoleGetter = Callable[[GraphQLResolveInfo], str | None]


def default_role_getter(info: GraphQLResolveInfo) -> str | None:
    """Read ``role`` from a dict context or from a context object's attribute."""
    context = info.context
    if context is None:
        return None
    if isinstance(context, dict):
        return context.get("role")
    return getattr(context, "role", None)


def enforcer_middleware(
    enforcer: Any,
    *,
    role_getter: RoleGetter = default_role_getter,
    allow_introspection: bool = False,
) -> Callable[..., Any]:
    """Build a graphql-core middleware that authorizes every field with Casbin.

    :param enforcer: a ``casbin.Enforcer`` (anything with ``enforce(role, path, action)``).
    :param role_getter: extracts the role from ``info``; defaults to ``context["role"]``
        (or ``context.role``). Missing/``None`` roles are treated as anonymous (``"*"``).
    :param allow_introspection: let ``__schema``, ``__type`` and ``__typename`` through
        without consulting the enforcer.
    """

    def graphql_middleware(next, root, info, **args):  # noqa: A002
        if allow_introspection and info.field_name.startswith("__"):
            return next(root, info, **args)

        role = role_getter(info) or ANONYMOUS
        path = info_to_path(info)
        action = info.operation.operation.value

        if enforcer.enforce(role, path, action):
            return next(root, info, **args)

        name = "anonymous" if role == ANONYMOUS else role
        raise PermissionInsufficientError(
            f"{name} can not {action} {path}", role=role, path=path, action=action
        )

    return graphql_middleware
