
import pytest
from unittest.mock import patch, Mock

from rag import answer_question


FALLBACK = "I don't have enough information to answer that."


@patch("rag.generate_answer")
@patch("rag.retrieve_chunks")
@patch("rag.get_embedding_model")
def test_no_chunks_retrieved(
    mock_embedding_model,
    mock_retrieve_chunks,
    mock_generate_answer,
):
    mock_embedding_model.return_value.embed_query.return_value = [0.1, 0.2]
    mock_retrieve_chunks.return_value = []

    result = answer_question(
        session=Mock(),
        user_id=1,
        question="What is machine learning?",
    )

    assert result == FALLBACK
    mock_generate_answer.assert_not_called()


@patch("rag.generate_answer")
@patch("rag.retrieve_chunks")
@patch("rag.get_embedding_model")
def test_chunks_with_empty_content(
    mock_embedding_model,
    mock_retrieve_chunks,
    mock_generate_answer,
):
    mock_embedding_model.return_value.embed_query.return_value = [0.1, 0.2]

    empty_chunk = Mock()
    empty_chunk.content = "   "

    mock_retrieve_chunks.return_value = [(empty_chunk, 0.5)]

    result = answer_question(
        session=Mock(),
        user_id=1,
        question="What is machine learning?",
    )

    assert result == FALLBACK
    mock_generate_answer.assert_not_called()


@patch("rag.retrieve_chunks")
@patch("rag.get_embedding_model")
def test_retrieval_failure(
    mock_embedding_model,
    mock_retrieve_chunks,
):
    mock_embedding_model.return_value.embed_query.return_value = [0.1, 0.2]

    mock_retrieve_chunks.side_effect = RuntimeError("Database unavailable")

    with pytest.raises(RuntimeError, match="Database unavailable"):
        answer_question(
            session=Mock(),
            user_id=1,
            question="What is machine learning?",
        )


@patch("rag.get_embedding_model")
def test_embedding_failure(mock_embedding_model):

    mock_embedding_model.return_value.embed_query.side_effect = RuntimeError(
        "Embedding service unavailable"
    )

    with pytest.raises(RuntimeError, match="Embedding service unavailable"):
        answer_question(
            session=Mock(),
            user_id=1,
            question="What is machine learning?",
        )


@patch("rag.generate_answer")
@patch("rag.retrieve_chunks")
@patch("rag.get_embedding_model")
def test_successful_answer(
    mock_embedding_model,
    mock_retrieve_chunks,
    mock_generate_answer,
):
    mock_embedding_model.return_value.embed_query.return_value = [0.1, 0.2]

    chunk = Mock()
    chunk.content = "Machine learning is a branch of artificial intelligence."

    mock_retrieve_chunks.return_value = [(chunk, 0.2)]

    mock_generate_answer.return_value = "Machine learning is a branch of AI."

    result = answer_question(
        session=Mock(),
        user_id=1,
        question="What is machine learning?",
    )

    assert result == "Machine learning is a branch of AI."

    mock_generate_answer.assert_called_once()