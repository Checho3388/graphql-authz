#!/usr/bin/env python

"""Tests for `graphql_authz` package."""
import os

import casbin
import pytest
from graphql import (
    GraphQLArgument,
    GraphQLField,
    GraphQLInt,
    GraphQLList,
    GraphQLNonNull,
    GraphQLObjectType,
    GraphQLSchema,
    GraphQLString,
    graphql_sync,
)

from graphql_authz import enforcer_middleware

TESTS_PATH = os.path.dirname(__file__)


def given_a_graphql_schema() -> GraphQLSchema:
    ticket_type = GraphQLObjectType(
        name="TicketType", fields={
            "id": GraphQLField(GraphQLInt),
            "message": GraphQLField(GraphQLString),
        }
    )
    member_type = GraphQLObjectType(
        name="MemberType", fields={
            "id": GraphQLField(GraphQLInt),
            "name": GraphQLField(GraphQLString),
            "tickets": GraphQLField(
                GraphQLList(ticket_type),
                resolve=lambda member, _info: [
                    {"id": 1, "message": f"Member {member['id']}, Ticket: 1"},
                    {"id": 2, "message": f"Member {member['id']}, Ticket: 2"},
                    {"id": 3, "message": f"Member {member['id']}, Ticket: 3"},
                    {"id": 4, "message": f"Member {member['id']}, Ticket: 4"},
                ]
            ),
        }
    )
    project_type = GraphQLObjectType(
        name="ProjectType", fields={
            "id": GraphQLNonNull(GraphQLInt),
            "name": GraphQLField(GraphQLString),
            "members": GraphQLField(
                GraphQLList(member_type),
                resolve=lambda project, _info: [
                    {"id": 1, "name": f"Project {project['id']}, Member: 1"},
                    {"id": 2, "name": f"Project {project['id']}, Member: 2"},
                ]
            ),
        }
    )
    query_type = GraphQLObjectType(
        name="Query", fields={
            "project": GraphQLField(
                project_type,
                args={
                    "id": GraphQLArgument(
                        GraphQLInt
                    )
                },
                resolve=lambda _source, _info, id:
                {"id": id, "name": f"Project {id}"}
            ),
            "projects": GraphQLField(
                GraphQLList(project_type),
                resolve=lambda _source, _info, id: [
                    {"id": 1, "name": "Project 1"},
                    {"id": 2, "name": "Project 2"},
                ]
            ),
        }
    )
    return GraphQLSchema(query_type)


def given_an_enforcer():
    return casbin.Enforcer(
        os.path.join(TESTS_PATH, "casbin_files/graphql.conf"),
        os.path.join(TESTS_PATH, "casbin_files/policy.csv")
    )


def test_graphql_middleware():
    schema = given_a_graphql_schema()
    enforcer = given_an_enforcer()

    query = """{
        project(id: 2) {
            id name members {
                id name tickets {
                    id message
                }
            }
        }
    }"""
    casbin_middleware = enforcer_middleware(enforcer)

    response = graphql_sync(schema, query, middleware=[casbin_middleware], context_value={"role": "user"})

    assert response.errors[0].formatted == {
        "message": "user can not query project.name",
        "path": ['project', 'name'],
        "locations": [{'line': 3, 'column': 16}]
    }
    assert response.errors[1].formatted == {
        "message": "user can not query project.members.tickets.message",
        "path": ['project', 'members', 0, 'tickets', 0, 'message'],
        "locations": [{'line': 5, 'column': 24}]
    }
    assert response.errors[2].formatted == {
        "message": "user can not query project.members.tickets.message",
        "path": ['project', 'members', 0, 'tickets', 1, 'message'],
        "locations": [{'line': 5, 'column': 24}]
    }
    assert response.errors[3].formatted == {
        "message": "user can not query project.members.tickets.message",
        "path": ['project', 'members', 0, 'tickets', 2, 'message'],
        "locations": [{'line': 5, 'column': 24}]
    }
    assert response.errors[4].formatted == {
        "message": "user can not query project.members.tickets.message",
        "path": ['project', 'members', 0, 'tickets', 3, 'message'],
        "locations": [{'line': 5, 'column': 24}]
    }
    assert response.errors[5].formatted == {
        "message": "user can not query project.members.tickets.message",
        "path": ['project', 'members', 1, 'tickets', 0, 'message'],
        "locations": [{'line': 5, 'column': 24}]
    }
    assert response.errors[6].formatted == {
        "message": "user can not query project.members.tickets.message",
        "path": ['project', 'members', 1, 'tickets', 1, 'message'],
        "locations": [{'line': 5, 'column': 24}]
    }
    assert response.errors[7].formatted == {
        "message": "user can not query project.members.tickets.message",
        "path": ['project', 'members', 1, 'tickets', 2, 'message'],
        "locations": [{'line': 5, 'column': 24}]
    }
    assert response.errors[8].formatted == {
        "message": "user can not query project.members.tickets.message",
        "path": ['project', 'members', 1, 'tickets', 3, 'message'],
        "locations": [{'line': 5, 'column': 24}]
    }
    assert response.data == {
        'project': {
            'id': 2,
            'name': None,
            'members': [{
                'id': 1, 'name': 'Project 2, Member: 1',
                'tickets': [{'id': 1, 'message': None}, {'id': 2, 'message': None},
                            {'id': 3, 'message': None}, {'id': 4, 'message': None}]
            }, {
                'id': 2, 'name': 'Project 2, Member: 2',
                'tickets': [{'id': 1, 'message': None}, {'id': 2, 'message': None},
                            {'id': 3, 'message': None}, {'id': 4, 'message': None}]
            }]
        }
    }


@pytest.mark.parametrize("context", ({"role": "*"}, {}))
def test_graphql_middleware_as_anonymous(context):
    schema = given_a_graphql_schema()
    enforcer = given_an_enforcer()

    query = """{
        project(id: 2) {
            id name
        }
    }"""
    casbin_middleware = enforcer_middleware(enforcer)

    response = graphql_sync(schema, query, middleware=[casbin_middleware], context_value=context)

    assert response.errors[0].formatted == {
        "message": "anonymous can not query project.name",
        "path": ['project', 'name'],
        "locations": [{'line': 3, 'column': 16}]
    }
    assert response.data == {'project': {'id': 2, 'name': None}}


def test_graphql_middleware_unauthorized_querying_non_nullable_fields():
    schema = given_a_graphql_schema()
    enforcer = casbin.Enforcer(
        os.path.join(TESTS_PATH, "casbin_files/graphql.conf"),
        os.path.join(TESTS_PATH, "casbin_files/policy_with_project_id_restricted.csv")
    )

    query = """{
        project(id: 2) {
            id name
        }
    }"""
    casbin_middleware = enforcer_middleware(enforcer)

    response = graphql_sync(schema, query, middleware=[casbin_middleware], context_value={"role": "unathorized_user"})

    assert response.errors[0].formatted == {
        "message": "unathorized_user can not query project.id",
        "path": ['project', 'id'],
        "locations": [{'line': 3, 'column': 13}]
    }
    assert response.data == {'project': None}


def _enforcer_from(policy: str, tmp_path):
    policy_file = tmp_path / "policy.csv"
    policy_file.write_text(policy)
    return casbin.Enforcer(
        os.path.join(TESTS_PATH, "casbin_files/graphql.conf"), str(policy_file)
    )


def test_aliases_cannot_bypass_policy(tmp_path):
    enforcer = _enforcer_from("p, user, project, query\np, user, project.id, query\n", tmp_path)
    query = "{ p: project(id: 1) { n: name i: id } }"

    response = graphql_sync(
        given_a_graphql_schema(), query,
        middleware=[enforcer_middleware(enforcer)], context_value={"role": "user"},
    )

    assert response.data == {"p": {"n": None, "i": 1}}
    assert [e.message for e in response.errors] == ["user can not query project.name"]


def test_fragments_are_resolved(tmp_path):
    enforcer = _enforcer_from(
        "p, user, project, query\np, user, project.members, query\n"
        "p, user, project.members.id, query\n", tmp_path)
    query = """
        query { project(id: 1) { ...P } }
        fragment P on ProjectType { members { id name } }
    """

    response = graphql_sync(
        given_a_graphql_schema(), query,
        middleware=[enforcer_middleware(enforcer)], context_value={"role": "user"},
    )

    assert {e.message for e in response.errors} == {"user can not query project.members.name"}


def test_object_context_and_custom_role_getter(tmp_path):
    enforcer = _enforcer_from("p, user, project, query\np, user, project.id, query\n", tmp_path)

    class Ctx:
        role = "user"

    schema = given_a_graphql_schema()
    query = "{ project(id: 1) { id } }"
    assert graphql_sync(schema, query, middleware=[enforcer_middleware(enforcer)],
                        context_value=Ctx()).data == {"project": {"id": 1}}
    assert graphql_sync(
        schema, query, middleware=[enforcer_middleware(enforcer, role_getter=lambda i: "user")],
    ).data == {"project": {"id": 1}}


def test_none_role_is_anonymous():
    response = graphql_sync(
        given_a_graphql_schema(), "{ project(id: 1) { name } }",
        middleware=[enforcer_middleware(given_an_enforcer())], context_value={"role": None},
    )
    assert response.errors[0].message == "anonymous can not query project.name"


def test_introspection_is_denied_by_default_and_allowed_on_request(tmp_path):
    enforcer = _enforcer_from("", tmp_path)
    schema = given_a_graphql_schema()
    query = "{ __typename }"

    denied = graphql_sync(schema, query, middleware=[enforcer_middleware(enforcer)])
    allowed = graphql_sync(
        schema, query, middleware=[enforcer_middleware(enforcer, allow_introspection=True)])

    assert denied.errors
    assert allowed.data == {"__typename": "Query"}


def test_error_exposes_role_path_and_action():
    from graphql_authz import PermissionInsufficientError

    error = PermissionInsufficientError("x", role="r", path="a.b", action="query")
    assert (error.role, error.path, error.action) == ("r", "a.b", "query")


def test_legacy_authz_import_still_works():
    from authz.middleware import enforcer_middleware as legacy

    assert legacy is enforcer_middleware
