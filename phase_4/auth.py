from fastapi import Depends,HTTPException,Request
from fastapi.security import APIKeyHeader
from sqlalchemy.orm import Session

from db.dependencies import get_db
from db.repositories.users import get_user_by_api_key_hash
from security import hash_api_key


api_key_header = APIKeyHeader(
    name="X-API-Key",
    auto_error=False)

def get_api_key(request: Request,
                api_key: str = Depends(api_key_header),
                session: Session = Depends(get_db)) -> int:
    if not api_key:
        raise HTTPException(
            status_code=401,
            detail="API key is missing"
        )

    hashed_api_key = hash_api_key(api_key)
    user = get_user_by_api_key_hash(
        session=session,
        api_key_hash=hashed_api_key)
    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid API key"
        )
    request.state.user_id = user.id
    return user.id

