from sqlalchemy.orm import Session
from sqlalchemy import select, func

from db.models import Conversation, Message
from datetime import datetime, timezone


def create_conversation(
    session: Session,
    user_id: int,
    title: str = "New conversation",
) -> Conversation:

    conversation = Conversation(
        user_id=user_id,
        title=title,
    )

    session.add(conversation)
    session.flush()

    return conversation


def get_user_conversations(
    session: Session,
    user_id: int,
    skip: int,
    limit: int,
) -> tuple[list[Conversation], int]:

    count_statement = (
        select(func.count())
        .select_from(Conversation)
        .where(Conversation.user_id == user_id)
    )

    total = session.execute(count_statement).scalar_one()

    statement = (
        select(Conversation)
        .where(Conversation.user_id == user_id)
        .order_by(
            Conversation.updated_at.desc(),
            Conversation.id.desc(),
        )
        .offset(skip)
        .limit(limit)
    )

    conversations = session.execute(statement).scalars().all()

    return conversations, total


def get_user_conversation_by_id(
    session: Session,
    user_id: int,
    conversation_id: int,
) -> Conversation | None:

    statement = (
        select(Conversation)
        .where(
            Conversation.user_id == user_id,
            Conversation.id == conversation_id,
        )
    )

    conversation = session.execute(statement).scalar_one_or_none()

    return conversation


def create_message(
    session: Session,
    conversation: Conversation,
    role: str,
    content: str,
) -> Message:

    message = Message(
        conversation_id=conversation.id,
        role=role,
        content=content,
    )

    session.add(message)

    conversation.updated_at = datetime.now(timezone.utc)

    session.flush()

    return message


def get_conversation_messages(
    session: Session,
    conversation_id: int,
    skip: int,
    limit: int,
) -> tuple[list[Message], int]:

    count_statement = (
        select(func.count())
        .select_from(Message)
        .where(Message.conversation_id == conversation_id)
    )

    total = session.execute(count_statement).scalar_one()

    statement = (
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.asc(), Message.id.asc())
        .offset(skip)
        .limit(limit)
    )

    messages = session.execute(statement).scalars().all()

    return messages, total