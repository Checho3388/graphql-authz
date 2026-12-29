from pathlib import Path

import casbin
from ariadne import QueryType, graphql_sync, make_executable_schema

from graphql_authz import enforcer_middleware

HERE = Path(__file__).parent
middleware = enforcer_middleware(casbin.Enforcer(str(HERE / "model.conf"), str(HERE / "policy.csv")))

query_type = QueryType()
query_type.set_field("hello", lambda *_: "world")
query_type.set_field("secret", lambda *_: "42")
schema = make_executable_schema("type Query { hello: String secret: String }", query_type)


def execute(query: str, role: str):
    return graphql_sync(schema, {"query": query}, context_value={"role": role}, middleware=[middleware])
