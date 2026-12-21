

class PermissionInsufficientError(Exception):
    """Raised when a role is not allowed to access a GraphQL field."""

    def __init__(
        self,
        message: str = "",
        *,
        role: str | None = None,
        path: str | None = None,
        action: str | None = None,
    ) -> None:
        super().__init__(message)
        self.role = role
        self.path = path
        self.action = action
