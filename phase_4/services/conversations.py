import logging

from sqlalchemy.orm import Session

from db.models import Conversation, Message
from db.repositories.conversations import (
    create_conversation,
    get_user_conversations,
    get_user_conversation_by_id,
    create_message,
    get_conversation_messages,
)
logger = logging.getLogger(__name__)



def create_conversation_service(
    session: Session,
    user_id: int,
    title: str = "New conversation",
) -> Conversation:

    try:
        conversation = create_conversation(
            session=session,
            user_id=user_id,
            title=title,
        )

        session.commit()

        logger.info(
            "Conversation created successfully: conversation_id=%d, user_id=%d",
            conversation.id,
            user_id,
        )

        return conversation

    except Exception:
        session.rollback()

        logger.exception(
            "Failed to create conversation: user_id=%d",
            user_id,
        )

        raise

def list_conversations_service(
    session: Session,
    user_id: int,
    skip: int,
    limit: int,
) -> tuple[list[Conversation], int]:
    try:
        conversations, total = get_user_conversations(
            session=session,
            user_id=user_id,
            skip=skip,
            limit=limit,
        )

        return conversations, total

    except Exception:
        logger.exception(
            "Failed to retrieve conversations: user_id=%d",
            user_id,
        )
        raise


def get_conversation_service(
    session: Session,
    user_id: int,
    conversation_id: int,
) -> Conversation | None:
    try:
        conversation = get_user_conversation_by_id(
            session=session,
            user_id=user_id,
            conversation_id=conversation_id,
        )

        return conversation

    except Exception:
        logger.exception(
            "Failed to retrieve conversation: user_id=%d, conversation_id=%d",
            user_id,
            conversation_id,
        )
        raise

def add_message_service(
    session: Session,
    user_id: int,
    conversation_id: int,
    role: str,
    content: str,
) -> Message | None :
    try:
        conversation = get_user_conversation_by_id(
            session=session,
            user_id=user_id,
            conversation_id=conversation_id,
        )
        if conversation is None:
            logger.warning(
                "Conversation not found: user_id=%d, conversation_id=%d",
                user_id,
                conversation_id,
            )
            return None

        if role not in ("user", "assistant", "system"):
            logger.warning(
                "Invalid role: user_id=%d, conversation_id=%d, role=%s",
                user_id,
                conversation_id,
                role,
            )
            raise ValueError("Invalid role")

        message = create_message(
            session=session,
            conversation=conversation,
            role=role,
            content=content,
        )

        session.commit()

        logger.info(
            "Message created successfully: message_id=%d, conversation_id=%d, role=%s",
            message.id,
            conversation_id,
            role,
        )

        return message

    except Exception:
        session.rollback()

        logger.exception(
            "Failed to create message: conversation_id=%d, role=%s",
            conversation_id,
            role,
        )

        raise

def get_conversation_messages_service(
    session: Session,
    user_id: int,
    conversation_id: int,
    skip: int,
    limit: int,
) -> tuple[list[Message], int] | None:
    try:
        conversation = get_user_conversation_by_id(
            session=session,
            user_id=user_id,
            conversation_id=conversation_id,
        )
        if conversation is None:
            logger.warning(
                "Conversation not found: user_id=%d, conversation_id=%d",
                user_id,
                conversation_id,
            )
            return None
        messages, total = get_conversation_messages(
            session=session,
            conversation_id=conversation_id,
            skip=skip,
            limit=limit,
        )
        return messages, total

    except Exception:
        logger.exception(
            "Failed to retrieve conversation messages: user_id=%d, conversation_id=%d",
            user_id,
            conversation_id,
        )
        raise
