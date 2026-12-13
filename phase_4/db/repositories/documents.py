from sqlalchemy.orm import Session
from sqlalchemy import select,func
from db.models import Document,DocumentChunk


def create_document(
    session: Session,
    user_id: int,
    filename: str,
    file_type: str,
    storage_key: str,
    file_size: int,
) -> Document:
    document = Document(
        user_id=user_id,
        filename=filename,
        file_type=file_type,
        storage_key=storage_key,
        file_size=file_size,
        status="PROCESSING",
    )

    session.add(document)
    session.flush()

    return document


def create_document_chunk(
        session : Session,
        document_id : int,
        chunk_index: int,
        content: str,
        page_number: int | None,
        embedding: list[float],
        chunk_metadata: dict,
) ->DocumentChunk :
        chunk = DocumentChunk(
        document_id=document_id,
        chunk_index=chunk_index,
        content=content,
        page_number=page_number,
        embedding=embedding,
        chunk_metadata=chunk_metadata,
    )



        session.add(chunk)
        session.flush()

        return chunk

def get_user_documents(
            session : Session,
            user_id : int,
            skip : int,
            limit : int
) -> tuple[list[Document], int]:

      count_statement = (
            select(func.count())
            .select_from(Document)
            .where(Document.user_id == user_id)
      )
      total = session.execute(count_statement).scalar_one()

      statement = (
      select(Document)
      .where(Document.user_id == user_id)
      .order_by(Document.created_at.desc(),Document.id.desc())
      .offset(skip)
      .limit(limit)
      )

      documents = session.execute(statement).scalars().all()


      return documents, total


def get_user_document_by_id(
            session : Session,
            user_id : int,
            document_id : int
) -> Document | None:

      statement = (
      select(Document)
      .where(Document.user_id == user_id, Document.id == document_id)
      )

      document = session.execute(statement).scalar_one_or_none()

      return document


def delete_document(session: Session,
                    document: Document) -> None:
    session.delete(document)
    session.flush()