import logging
import uuid
from pathlib import Path

from sqlalchemy.orm import Session

from settings import settings
from db.repositories.documents import (
    get_user_document_by_id,
    delete_document,
)

logger = logging.getLogger(__name__)


def delete_user_document(
    session: Session,
    user_id: int,
    document_id: int,
) -> bool:

    document = get_user_document_by_id(
        session=session,
        user_id=user_id,
        document_id=document_id,
    )

    if document is None:
        return False

    storage_key = document.storage_key

    # Prevent storage_key from escaping the uploads directory.
    if Path(storage_key).name != storage_key:
        raise ValueError("Invalid document storage key")

    file_path = settings.upload_dir / storage_key

    # Temporarily rename the file so it can be restored if the
    # database transaction fails.
    temporary_path = None

    if file_path.exists():
        temporary_path = settings.upload_dir / (
            f".{storage_key}.{uuid.uuid4().hex}.deleting"
        )
        file_path.rename(temporary_path)

    try:
        delete_document(session, document)
        session.commit()

    except Exception:
        session.rollback()

        if temporary_path and temporary_path.exists():
            try:
                temporary_path.rename(file_path)
            except OSError:
                logger.exception(
                    "Failed to restore document file: %s",
                    temporary_path,
                )

        logger.exception(
            "Document deletion failed: document_id=%d",
            document_id,
        )
        raise

    # Database deletion succeeded. Permanently remove the file.
    if temporary_path and temporary_path.exists():
        try:
            temporary_path.unlink()
        except OSError:
            logger.exception(
                "Database record deleted, but temporary file cleanup failed: %s",
                temporary_path,
            )

    return True