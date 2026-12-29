from pathlib import Path

import casbin
import graphene

from graphql_authz import enforcer_middleware

HERE = Path(__file__).parent
middleware = enforcer_middleware(casbin.Enforcer(str(HERE / "model.conf"), str(HERE / "policy.csv")))


class Query(graphene.ObjectType):
    hello = graphene.String(default_value="world")
    secret = graphene.String(default_value="42")


schema = graphene.Schema(query=Query)


def execute(query: str, role: str):
    return schema.execute(query, context_value={"role": role}, middleware=[middleware])
