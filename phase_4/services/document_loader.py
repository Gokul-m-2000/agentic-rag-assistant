import logging
from pathlib import Path
from langchain_community.document_loaders import (
    TextLoader,
    PyPDFLoader,
)
from langchain_core.documents import Document

from settings import settings

logger = logging.getLogger(__name__)



def load_document(file_path: Path) -> list[Document]:

    extension = file_path.suffix.lower()

    if extension not in settings.allowed_extensions:
        raise ValueError("Unsupported file format")

    try:
        if extension in {".txt", ".md"}:
            loader = TextLoader(
                str(file_path),
                encoding="utf-8"
            )

        elif extension == ".pdf":
            loader = PyPDFLoader(str(file_path))

        documents = loader.load()

        if not documents:
            raise ValueError("No content extracted from document")

        if not any(doc.page_content.strip() for doc in documents):
            raise ValueError("Document contains no extractable text")

        logger.info(
            "Document loaded successfully: filename=%s pages=%d",
            file_path.name,
            len(documents)
        )

        return documents

    except Exception:
        logger.exception(
            "Document loading failed: filename=%s",
            file_path.name
        )
        raise