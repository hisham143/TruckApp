from typing import Optional, Sequence

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError

from app.core.config import settings
from app.db.session import get_session
from sqlalchemy.future import select
from app.models import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")
ALGORITHM = "HS256"


class TokenData:
    def __init__(self, sub: Optional[str] = None, tenant_id: Optional[str] = None, role: Optional[str] = None):
        self.sub = sub
        self.tenant_id = tenant_id
        self.role = role


async def get_current_user(token: str = Depends(oauth2_scheme)) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM], options={"verify_exp": False})
        sub: Optional[str] = payload.get("sub")
        if sub is None:
            raise credentials_exception
        token_data = TokenData(sub=sub, tenant_id=payload.get("tenant_id"), role=payload.get("role"))
    except JWTError:
        raise credentials_exception

    async with get_session() as session:
        q = await session.execute(select(User).where(User.id == token_data.sub))
        user = q.scalars().first()
        if user is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
        return user


async def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    if not current_user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Inactive user")
    return current_user


def require_role(*roles: Sequence[str]):
    def role_dependency(current_user: User = Depends(get_current_active_user)) -> User:
        if current_user.role not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient privileges")
        return current_user

    return role_dependency
