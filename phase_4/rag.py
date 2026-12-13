import logging
from sqlalchemy.orm import Session
from services.embedding import get_embedding_model
from services.retrieval import retrieve_chunks
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from db.models import DocumentChunk
from settings import settings


logger = logging.getLogger(__name__)





def build_context(results : list[ tuple [DocumentChunk ,float] ] ) -> str :

    context=[]

    for chunk,_ in results:
        if chunk.content and chunk.content.strip():
                context.append(chunk.content)

    return '\n\n'.join(context)



def generate_answer(question : str, context :str ):

        prompt=ChatPromptTemplate.from_messages([
                (
                    "system",
                            """ You are an Assistant.
                                Answer the question using only the provided context. If the answer isn't in the context, return :
                                "I don't have enough information to answer that."

                                RULES:
                                1.give a simple,structured and comprehensive answer in not more than 5 sentences for only the questions you find answers fro the context.
                                2.The answer should naturally cover what, why, how, applications, examples, and future if the context contains that information.
                                3.Dont hallucinate or try to answer yourself for the questions that you cannot find answers from the context.
                                4.Do not use markdown
                                5.Do not return Json

                                INPUT QUESTION EXAMPLE
                                "What is Machine Learning"
                                """
                ),
                ("human",
                """
                    CONTEXT:

                    {context}

                    USER QUESTION:

                    {question}
                """
                )
            ])


        prompt_value=prompt.invoke({
             "context":context,
             "question":question
        })

        llm=ChatGoogleGenerativeAI(model=settings.generation_model,
                                            api_key=settings.google_api_key,
                                                        temperature=0
                                                            )


        response=llm.invoke(prompt_value)

        answer=response.text

        return answer




def answer_question(session: Session,
                    user_id : int,
                    question : str ) :
        try:

            logger.info("RAG question processing started")

            embeddings=get_embedding_model()

            embedded_query=embeddings.embed_query(question)

            if not embedded_query:
                raise ValueError("Embedded query empty")

            results=retrieve_chunks(
                 session=session,
                 user_id=user_id,
                 query_embedding=embedded_query,
                 top_k=settings.top_n_chunks)

            logger.info("Retrieved %d chunks for user_id=%s", len(results), user_id)

            if not results:
                logger.info(
                    "No chunks retrieved for user_id=%s",
                    user_id
                )
                return "I don't have enough information to answer that."

            context=build_context(results)

            if not context.strip():
                logger.warning(
                "Retrieved chunks contained no usable content for user_id=%s",
                user_id
                )
                return "I don't have enough information to answer that."

            answer=generate_answer(question=question,
                                   context=context)


            logger.info("RAG process completed")

            return answer


        except Exception:
             logger.exception("RAG question processing failed")
             raise