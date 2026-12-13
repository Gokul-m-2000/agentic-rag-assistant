from sqlalchemy.orm import Session
from sqlalchemy import select
from db.models import User


def get_user_by_api_key_hash(session: Session, api_key_hash: str) -> User | None:
    """
    Retrieve a user by their API key hash.

    Args:
        session (Session): The SQLAlchemy session.
        api_key_hash (str): The hashed API key.

    Returns:
        User | None: The user object if found, otherwise None.
    """
    stmt = select(User).where(User.api_key_hash == api_key_hash)
    result = session.execute(stmt).scalar_one_or_none()
    return result
