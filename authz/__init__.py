"""Deprecated: import from ``graphql_authz`` instead."""
import warnings

from graphql_authz import __version__  # noqa: F401

warnings.warn(
    "The 'authz' package is deprecated; use 'graphql_authz'.",
    DeprecationWarning,
    stacklevel=2,
)
