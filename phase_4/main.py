
from schemas import (
    Question,
    Answer,
    HealthResponse,
    DocumentUploadResponse,
    DocumentListResponse,
    DocumentListItem,
    DocumentDeleteResponse,
    ConversationCreate,
    ConversationResponse,
    ConversationListResponse,
    MessageCreate,
    MessageResponse,
    MessageListResponse,
)
from fastapi import FastAPI,Request,UploadFile,File,HTTPException,Query

import logging
from logging_config import configure_logging
import uuid
from request_context import request_id
import time
from fastapi.responses import JSONResponse


from fastapi import Depends
from auth import get_api_key
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from rate_limit import limiter
from sqlalchemy.orm import Session
from db.dependencies import get_db
from rag import answer_question
from sqlalchemy import text
from pathlib import Path

from settings import settings

from services.document_loader import load_document
from services.ingestion import ingest_document
from db.repositories.documents import get_user_documents,get_user_document_by_id
from services.document_management import delete_user_document
from services.conversations import (
    create_conversation_service,
    list_conversations_service,
    get_conversation_service,
    add_message_service,
    get_conversation_messages_service
)






configure_logging()

logger=logging.getLogger(__name__)





app=FastAPI()


app.state.limiter=limiter


app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler)


@app.exception_handler(Exception)
async def general_exception_handler(request:Request,exc:Exception):
    logger.exception("unexpected error!")
    return JSONResponse(
          status_code=500,
          content={"detail":"Internal server error"}
     )





@app.middleware("http")
async def request_id_middleware(request:Request,call_next):
    request_id_value=str(uuid.uuid4())

    token=request_id.set(request_id_value)

    timer=time.perf_counter()
    status_code=500
    try:
        response=await call_next(request)
        status_code=response.status_code
        response.headers["X-Request-ID"] = request_id_value
        return response
    finally:
        duration=time.perf_counter()-timer
        logger.info("Request completed : method=%s path=%s status_code=%d duration=%.4f seconds",
        request.method,
        request.url.path,
        status_code,
        duration)

        request_id.reset(token)










@app.get("/")
def home():
    logger.info("Home endpoint called")
    return {"message":"hello"}



@app.get("/health",response_model=HealthResponse)
def health(session: Session = Depends(get_db)):
    logger.info("Health endpoint called")
    session.execute(text("SELECT 1"))
    logger.info("Health check passed")
    return {"status":"ok",
            "database":"connected"
            }




@app.post("/ask",response_model=Answer)
@limiter.limit("5/minute")
def ask(question_request:Question,
        request:Request,
        user_id:int=Depends(get_api_key),
        session: Session = Depends(get_db)
         ):

    logger.info("Ask endpoint called")

    answer=answer_question(session=session,
                        user_id=user_id,
                        question=question_request.question)
    logger.info("answer received successfully")
    return {"answer":answer}



@app.post("/upload-document",response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    user_id: int = Depends(get_api_key),
    session: Session = Depends(get_db)
    ):

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is missing"
            )
    filename = Path(file.filename).name
    extension = Path(filename).suffix.lower()
    if extension not in settings.allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file format. Allowed formats: PDF, TXT, MD"
        )


    storage_filename = f"{uuid.uuid4()}{extension}"
    file_path = settings.upload_dir / storage_filename

    settings.upload_dir.mkdir(parents=True, exist_ok=True)

    total_size = 0

    try:
        with open(file_path, "wb") as buffer:
            while True:
                chunk = await file.read(1024 * 1024)

                if not chunk:
                    break
                if total_size == 0 and extension == ".pdf":
                    if not chunk.startswith(b"%PDF-"):
                        raise HTTPException(
                            status_code=400,
                            detail="Invalid PDF file"
                        )
                total_size += len(chunk)

                if total_size > settings.max_upload_size:
                    raise HTTPException(
                        status_code=413,
                        detail="File exceeds the 10 MB upload limit"
                    )

                buffer.write(chunk)
            if total_size == 0:
                raise HTTPException(
                    status_code=400,
                    detail="Uploaded file is empty"
                )

    except HTTPException:
        if file_path.exists():
            file_path.unlink()
        raise

    except Exception:
        if file_path.exists():
            file_path.unlink()
        raise

    finally:
        await file.close()

    try:

        documents=load_document(file_path)
        result=ingest_document(session=session,
                            user_id=user_id,
                            filename=filename,
                            file_type=extension,
                            storage_key=storage_filename,
                            file_size=total_size,
                            documents=documents)



    except Exception as e:
       logger.exception("Document ingestion failed")
       try:
           if file_path.exists():
               file_path.unlink()
       except OSError as e:
           logger.error(
            "Failed to delete file : %s, error: %s",
            file_path,
            str(e))


       raise

    return DocumentUploadResponse(**result)



@app.get("/documents",response_model=DocumentListResponse)
def list_documents(
    user_id: int = Depends(get_api_key),
    session: Session = Depends(get_db),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100)
):
    logger.info("List documents endpoint called")
    documents, total = get_user_documents(session=session, user_id=user_id, skip=skip, limit=limit)
    logger.info("Documents retrieved successfully : user_id=%d, total=%d, skip=%d, limit=%d ,count=%d", user_id, total, skip, limit, len(documents))
    return {
        "documents": documents,
        "total": total,
        "skip": skip,
        "limit": limit
    }





@app.get("/documents/{document_id}",response_model=DocumentListItem)
def get_document(
    document_id: int,
    user_id: int = Depends(get_api_key),
    session: Session = Depends(get_db)
):
    logger.info("Get document endpoint called : document_id=%d, user_id=%d", document_id, user_id)
    document = get_user_document_by_id(session=session, user_id=user_id, document_id=document_id)
    if document is None:
        logger.warning("Document not found : document_id=%d, user_id=%d", document_id, user_id)
        raise HTTPException(status_code=404, detail="Document not found")
    logger.info("Document retrieved successfully : document_id=%d, user_id=%d", document_id, user_id)
    return document


@app.delete("/documents/{document_id}",response_model=DocumentDeleteResponse)
def delete_document_endpoint(
    document_id: int,
    user_id: int = Depends(get_api_key),
    session: Session = Depends(get_db)
):
    logger.info("Delete document endpoint called : document_id=%d, user_id=%d", document_id, user_id)
    result = delete_user_document(session=session, user_id=user_id, document_id=document_id)
    if not result:
        logger.warning("Document not found : document_id=%d, user_id=%d", document_id, user_id)
        raise HTTPException(status_code=404, detail="Document not found")
    logger.info("Document deleted successfully : document_id=%d, user_id=%d", document_id, user_id)
    return DocumentDeleteResponse(status="success", message="Document deleted successfully")



@app.post(
    "/conversations",
    response_model=ConversationResponse,
    status_code=201
)
def create_conversation_endpoint(
    conversation_request: ConversationCreate,
    user_id: int = Depends(get_api_key),
    session: Session = Depends(get_db),
):
    logger.info(
        "Create conversation endpoint called: user_id=%d",
        user_id,
    )

    conversation = create_conversation_service(
        session=session,
        user_id=user_id,
        title=conversation_request.title,
    )

    logger.info(
        "Conversation created successfully: conversation_id=%d, user_id=%d",
        conversation.id,
        user_id,
    )

    return conversation

@app.get(
    "/conversations",
    response_model=ConversationListResponse,
    )
def list_conversations_endpoint(
    user_id: int = Depends(get_api_key),
    session: Session = Depends(get_db),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100)
):
    logger.info("List conversations endpoint called: user_id=%d", user_id)

    conversations, total = list_conversations_service(session=session, user_id=user_id, skip=skip, limit=limit)

    logger.info(
        "Conversations retrieved successfully: user_id=%d, total=%d, skip=%d, limit=%d, count=%d",
        user_id,
        total,
        skip,
        limit,
        len(conversations),
    )

    return {
        "conversations": conversations,
        "total": total,
        "skip": skip,
        "limit": limit
    }


@app.get(
    "/conversations/{conversation_id}",
    response_model=ConversationResponse,
    )
def conversation_by_id_endpoint(
    conversation_id: int,
    user_id: int = Depends(get_api_key),
    session: Session = Depends(get_db),
):
    logger.info(
        "Conversation_by_id endpoint called: conversation_id=%d, user_id=%d",
        conversation_id,
        user_id,
    )

    conversation = get_conversation_service(session=session, user_id=user_id, conversation_id=conversation_id)

    if conversation is None:
        logger.warning(
            "Conversation not found: conversation_id=%d, user_id=%d",
            conversation_id,
            user_id,
        )
        raise HTTPException(status_code=404, detail="Conversation not found")

    logger.info(
        "Conversation retrieved successfully: conversation_id=%d, user_id=%d",
        conversation_id,
        user_id,
    )

    return conversation

@app.post(
    "/conversations/{conversation_id}/messages",
    response_model=MessageResponse,
    status_code=201
)
def create_message_endpoint(
    conversation_id: int,
    message_request: MessageCreate,
    user_id: int = Depends(get_api_key),
    session: Session = Depends(get_db),
):
    logger.info(
        "Create message endpoint called: conversation_id=%d, user_id=%d",
        conversation_id,
        user_id,
    )

    message = add_message_service(
        session=session,
        user_id=user_id,
        conversation_id=conversation_id,
        role=message_request.role,
        content=message_request.content,
    )
    if message is None:
        logger.warning(
            "Conversation not found: conversation_id=%d, user_id=%d",
            conversation_id,
            user_id,
        )
        raise HTTPException(status_code=404, detail="Conversation not found")

    logger.info(
        "Message created successfully: message_id=%d, conversation_id=%d, user_id=%d",
        message.id,
        conversation_id,
        user_id,
    )

    return message


@app.get(
    "/conversations/{conversation_id}/messages",
    response_model=MessageListResponse,
)
def get_conversation_messages_endpoint(
    conversation_id: int,
    user_id: int = Depends(get_api_key),
    session: Session = Depends(get_db),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
):
    logger.info(
        "Get conversation messages endpoint called: conversation_id=%d, user_id=%d",
        conversation_id,
        user_id,
    )

    result = get_conversation_messages_service(
        session=session,
        user_id=user_id,
        conversation_id=conversation_id,
        skip=skip,
        limit=limit,
    )

    if result is None:
        logger.warning(
            "Conversation not found: conversation_id=%d, user_id=%d",
            conversation_id,
            user_id,
        )
        raise HTTPException(status_code=404, detail="Conversation not found")

    messages, total = result

    logger.info(
        "Messages retrieved successfully: conversation_id=%d, user_id=%d, total=%d, skip=%d, limit=%d, count=%d",
        conversation_id,
        user_id,
        total,
        skip,
        limit,
        len(messages),
    )

    return {
        "messages": messages,
        "total": total,
        "skip": skip,
        "limit": limit
    }