from typing import Optional


class PermissionInsufficientError(Exception):
    """Raised when a role is not allowed to access a GraphQL field."""

    def __init__(
        self,
        message: str = "",
        *,
        role: Optional[str] = None,
        path: Optional[str] = None,
        action: Optional[str] = None,
    ) -> None:
        super().__init__(message)
        self.role = role
        self.path = path
        self.action = action
