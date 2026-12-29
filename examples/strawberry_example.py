from pathlib import Path

import casbin
import strawberry
from strawberry.extensions import SchemaExtension

from graphql_authz import enforcer_middleware

HERE = Path(__file__).parent
middleware = enforcer_middleware(casbin.Enforcer(str(HERE / "model.conf"), str(HERE / "policy.csv")))


class CasbinExtension(SchemaExtension):
    def resolve(self, _next, root, info, *args, **kwargs):
        return middleware(_next, root, info, *args, **kwargs)


@strawberry.type
class Query:
    hello: str = "world"
    secret: str | None = "42"


schema = strawberry.Schema(query=Query, extensions=[CasbinExtension])


def execute(query: str, role: str):
    return schema.execute_sync(query, context_value={"role": role}, root_value=Query())
