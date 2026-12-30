from secrets import compare_digest

from fastapi import HTTPException, Request, Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

bearer = HTTPBearer(auto_error=False)


def current_principal(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Security(bearer),
) -> str:
    token = request.app.state.settings.demo_token
    if not credentials or not token or not compare_digest(credentials.credentials.encode(), token.encode()):
        raise HTTPException(401, "Invalid demo token", headers={"WWW-Authenticate": "Bearer"})
    return "demo-analyst"
