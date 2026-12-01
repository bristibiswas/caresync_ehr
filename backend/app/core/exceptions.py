class NotFoundError(Exception):
    """Raised when a requested record does not exist."""

    def __init__(self, entity: str, identifier: object) -> None:
        super().__init__(f"{entity} '{identifier}' was not found")
        
class AuthenticationError(Exception):
    """Raised when credentials or a token are missing, wrong or expired."""