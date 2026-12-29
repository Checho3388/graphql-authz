# graphql-authz

**Field-level authorization for Python GraphQL APIs, powered by [Casbin](https://casbin.org/).**
Drop-in middleware for [graphql-core 3](https://github.com/graphql-python/graphql-core): RBAC, ABAC, role
hierarchies and per-field access control, driven by a plain policy file.

[![PyPI](https://img.shields.io/pypi/v/graphql-authz.svg)](https://pypi.org/project/graphql-authz/)
[![Python](https://img.shields.io/pypi/pyversions/graphql-authz.svg)](https://pypi.org/project/graphql-authz/)
[![CI](https://github.com/Checho3388/graphql-authz/actions/workflows/ci.yml/badge.svg)](https://github.com/Checho3388/graphql-authz/actions/workflows/ci.yml)
[![codecov](https://codecov.io/gh/Checho3388/graphql-authz/branch/master/graph/badge.svg?token=QEJH0IRDBV)](https://codecov.io/gh/Checho3388/graphql-authz)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

- **Field-level policies**: allow `project.members.id` but not `project.members.email`.
- **Role inheritance** via Casbin groups (`g, user, editor`).
- **Alias- and fragment-safe**: policies see real field names, so `{ n: name }` can't dodge a rule.
- **Works with graphql-core 3.2+**: tested examples for [Graphene](examples/graphene_example.py),
  [Ariadne](examples/ariadne_example.py) and [Strawberry](examples/strawberry_example.py).
- Sync and async resolvers, fully typed, tiny (one middleware function).

## Installation

```shell
pip install graphql-authz
```

Python 3.11+.

## Quick start

`model.conf` ([Casbin model](https://casbin.org/docs/supported-models); ships in `examples/`):

```ini
[request_definition]
r = role, object, action

[policy_definition]
p = role, object, action

[role_definition]
g = _, _

[policy_effect]
e = some(where (p_eft == allow))

[matchers]
m = (g(r.role, p.role) || keyMatch(r.role, p.role)) && r.object == p.object && r.action == p.action
```

`policy.csv`: `role, field path, operation`:

```csv
p, *, hello, query
p, admin, secret, query
```

```python
import casbin
from graphql import GraphQLField, GraphQLObjectType, GraphQLSchema, GraphQLString, graphql_sync

from graphql_authz import enforcer_middleware

schema = GraphQLSchema(
    query=GraphQLObjectType("Query", {
        "hello": GraphQLField(GraphQLString, resolve=lambda *_: "world"),
        "secret": GraphQLField(GraphQLString, resolve=lambda *_: "42"),
    })
)

enforcer = casbin.Enforcer("model.conf", "policy.csv")
middleware = enforcer_middleware(enforcer)

ok = graphql_sync(schema, "{ hello }", middleware=[middleware], context_value={"role": "guest"})
assert ok.data == {"hello": "world"}

denied = graphql_sync(schema, "{ secret }", middleware=[middleware], context_value={"role": "guest"})
assert denied.errors[0].message == "guest can not query secret"
```

## How it works

For every resolved field the middleware calls `enforcer.enforce(role, path, action)`:

| Argument | Value |
| --- | --- |
| `role` | `context["role"]` (or `context.role`); missing/`None` means anonymous (`"*"`) |
| `path` | dotted field path without list indexes, e.g. `project.members.tickets.id` |
| `action` | the operation: `query`, `mutation` or `subscription` |

Denied fields raise `PermissionInsufficientError` (with `.role`, `.path`, `.action`), which GraphQL reports in
`errors` and sets the field to `null` (propagating through non-null fields).

## Options

```python
enforcer_middleware(
    enforcer,
    role_getter=lambda info: info.context.user.role,  # default: context["role"] / context.role
    allow_introspection=True,                          # skip __schema, __type, __typename
)
```

## FAQ

**How do I use it with Ariadne?** `make_executable_schema(...)` then
`GraphQL(schema, middleware=[enforcer_middleware(enforcer)], context_value=...)`; put the role in the context.

**Graphene?** `schema.execute(query, middleware=[enforcer_middleware(enforcer)], context_value=...)`.

**Strawberry?** Wrap the middleware in a `SchemaExtension`, as in
[the example](examples/strawberry_example.py).

**Does it support mutations and subscriptions?** Yes: the action in the policy is the operation type.

**Can I use another Casbin adapter (database, Redis, ...)?** Yes: pass any `casbin.Enforcer`.

**I used `from authz import ...`.** Still works but is deprecated; use `graphql_authz`.

## Contributing

```shell
pip install -e ".[dev]"
ruff check . && mypy graphql_authz && pytest
```

See the [changelog](CHANGELOG.md). Inspired by the Node.js
[node-casbin/graphql-authz](https://github.com/node-casbin/graphql-authz).

## License

MIT
