# Changelog

## 0.2.1
### Fixed
- Installable with Graphene 3 again: the minimum `graphql-core` is now 3.2 (0.2.0 required 3.3.2).
### Added
- Tested Graphene, Ariadne and Strawberry examples.

## 0.2.0
### Fixed
- **Security:** field aliases (`{ n: name }`) no longer bypass or confuse policies; paths now use real field names, including through fragments.
- A `None` role or a non-dict context object no longer crashes the middleware.
### Added
- `graphql_authz` package (the old `authz` import still works, with a `DeprecationWarning`).
- `role_getter` and `allow_introspection` options for `enforcer_middleware`.
- `PermissionInsufficientError` exposes `role`, `path` and `action`.
- Type hints (`py.typed`), `pyproject.toml` packaging, GitHub Actions CI (Python 3.11–3.13), Dependabot.
### Changed
- Requires Python 3.11+; depends on `pycasbin>=1.9` and `graphql-core>=3.1,<4` (previously pinned `casbin==1.9.3`).
