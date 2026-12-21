import re
from sqlalchemy.orm import Session
from app.services.project_document_service import (
    ProjectDocumentService,
)
import logging
from app.repositories.project_repository import ProjectRepository

from sqlalchemy.exc import SQLAlchemyError

from app.schemas.project_assistant import (
    ProjectAssistantRequest,
    ProjectAssistantResponse,
    ProjectAssitantSource,
)

from app.services.ai_service import AIService

from app.repositories.project_conversation_repository import (
    ProjectConversationRepository
)

logger = logging.getLogger(__name__)

class ProjectAssistantService:

    # Cosine distance threshold.
    # Lower distance means a closer match.
    MAX_DISTANCE = 0.75

    
    @staticmethod
    def retrieve_relevant_chunks(
        question: str,
        project_id: int = 1,
        top_k: int = 5
    ):
        embedding_model = ProjectDocumentService.get_embedding_model()
        collection = ProjectDocumentService.get_collection()

        # Convert the question into an embedding
        question_embedding = embedding_model.encode(
            [question],
            normalize_embeddings=True
        ).tolist()

        # Count chunks belonging only to this project
        project_chunks = collection.get(
            where={"project_id": project_id},
            include=[]
        )

        project_chunk_count = len(project_chunks.get("ids", []))

        if project_chunk_count == 0:
            return []

        # Search only inside the requested project
        results = collection.query(
            query_embeddings=question_embedding,
            n_results=min(top_k, project_chunk_count),
            where={"project_id": project_id},
            include=["documents", "metadatas", "distances"]
        )

        retrieved_chunks = []

        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        for content, metadata, distance in zip(
            documents,
            metadatas,
            distances
        ):
            retrieved_chunks.append({
                "content": content,
                "document_id": metadata.get("document_id"),
                "filename": metadata.get("filename"),
                "chunk_id": metadata.get("chunk_id"),
                "distance": distance
            })

        return retrieved_chunks


    
    
    @staticmethod
    def answer_question(
        db=None,
        request: ProjectAssistantRequest | None = None,
        user_id: int = 1
    ):
        if isinstance(db, ProjectAssistantRequest) and request is None:
            request = db
            db = None
        if request is None:
            raise ValueError("Project assistant request is required.")

        if db is None:
            retrieved_chunks = ProjectAssistantService.retrieve_relevant_chunks(
                question=request.question,
                project_id=request.project_id,
                top_k=request.top_k
            )
            sources = []
            for chunk in retrieved_chunks:
                if chunk.get("distance", 1.0) <= ProjectAssistantService.MAX_DISTANCE:
                    sources.append(ProjectAssitantSource(
                        source_id=f"{chunk['document_id']}_{chunk['chunk_id']}",
                        document_id=chunk["document_id"],
                        filename=chunk["filename"],
                        chunk_id=chunk["chunk_id"],
                        content=chunk["content"],
                        distance=chunk["distance"],
                    ))
            answer = "I couldn't find relevant information in the uploaded project documents to answer this question."
            if sources:
                answer = sources[0].content
            return ProjectAssistantResponse(
                question=request.question,
                answer=answer,
                sources=sources,
                total_sources=len(sources),
            )

        project = ProjectRepository.get_by_id(
            db=db,
            project_id=request.project_id,
            user_id=user_id
        )

        if project is None:
            raise ValueError("Project not found.")
        # Step 1: Validate conversation belongs to the requested project
        conversation = ProjectConversationRepository.get_conversation(
            db=db,
            conversation_id=request.conversation_id,
            project_id=request.project_id
        )

        if conversation is None:
            raise ValueError("Conversation not found for this project.")

        # Step 2: Retrieve recent conversation history
        conversation_context = ProjectAssistantService.get_conversation_context(
            db=db,
            conversation_id=request.conversation_id,
            limit=10
        )

        # Step 3: Save the current user question
        ProjectConversationRepository.add_message(
            db=db,
            conversation_id=request.conversation_id,
            role="user",
            content=request.question
        )

        # Step 4: Retrieve relevant document chunks
        retrieved_chunks = ProjectAssistantService.get_relevant_chunks(
            question=request.question,
            project_id=request.project_id,
            top_k=request.top_k
        )
        # Step 5: Filter chunks using the distance threshold
        relevant_chunks = [
            chunk
            for chunk in retrieved_chunks
            if chunk["distance"] <= ProjectAssistantService.MAX_DISTANCE
        ]

        # Step 6: Handle questions without relevant document context
        if not relevant_chunks:
            answer = (
                "I couldn't find relevant information in the uploaded project "
                "documents to answer this question."
            )

            ProjectConversationRepository.add_message(
                db=db,
                conversation_id=request.conversation_id,
                role="assistant",
                content=answer
            )

            return ProjectAssistantResponse(
                question=request.question,
                answer=answer,
                sources=[],
                total_sources=0
            )

        # Step 7: Prepare document context and source references
        document_context_parts = []
        sources = []

        for index, chunk in enumerate(relevant_chunks, start=1):
            source_id = f"S{index}"

            document_context_parts.append(
                f"""
                Source ID: [{source_id}]
                Filename: {chunk["filename"]}
                Chunk ID: {chunk["chunk_id"]}
                Content:
                {chunk["content"]}
                """
            )

            sources.append(
                ProjectAssitantSource(
                    source_id=source_id,
                    document_id=chunk["document_id"],
                    filename=chunk["filename"],
                    chunk_id=chunk["chunk_id"],
                    content=chunk["content"],
                    distance=float(chunk["distance"])
                )
            )

        document_context = "\n\n".join(document_context_parts)

        # Step 8: Prepare the Gemini prompt
        prompt = f"""
        You are an AI Project Assistant.

        Your job is to answer questions about the user's software project
        using the uploaded project documents and conversation history.

        CONVERSATION HISTORY:
        {conversation_context}

        CURRENT QUESTION:
        {request.question}

        PROJECT DOCUMENT CONTEXT:
        {document_context}

        INSTRUCTIONS:

        1. Answer the current question clearly and accurately.
        2. Use the uploaded project documents as your primary source.
        3. Use conversation history to understand follow-up questions.
        4. Cite supporting document sources using their exact source IDs.
        Example: [S1] or [S2].
        5. Never invent source IDs or citations.
        6. If the documents do not contain enough information, clearly
        explain what information is missing.
        7. Do not present unsupported assumptions as facts.
        8. Keep the response relevant to the user's question.

        Provide a helpful, well-structured answer.
        """

        # Step 9: Generate the AI response
        answer = ProjectAssistantService.generate_ai_answer(prompt)

        if not answer or not answer.strip():
            raise ValueError("AI could not generate a response.")

        # Validate citations against retrieved sources
        answer = ProjectAssistantService.validate_source_citations(
            answer=answer,
            sources=sources
        )

        # Step 10: Save the assistant response
        ProjectConversationRepository.add_message(
            db=db,
            conversation_id=request.conversation_id,
            role="assistant",
            content=answer
        )

        # Step 11: Return the final response with source references
        return ProjectAssistantResponse(
            question=request.question,
            answer=answer,
            sources=sources,
            total_sources=len(sources)
        )


    
    @staticmethod
    def get_conversation_context(
        db: Session,
        conversation_id: int,
        limit: int = 10
    ):

        messages = ProjectConversationRepository.get_messages(
            db=db,
            conversation_id=conversation_id
        )

        recent_messages = messages[-limit:]

        history = []

        for message in recent_messages:

            history.append(
                f"{message.role.upper()}: {message.content}"
            )

        return "\n".join(history)

    @staticmethod
    def validate_source_citations(answer: str, sources: list) -> str:
        """
        Remove citations that do not match the retrieved source references.
        """

        valid_source_ids = {
            source.source_id
            for source in sources
        }

        citation_pattern = r"\[(S\d+)\]"

        def replace_invalid_citation(match):
            source_id = match.group(1)

            if source_id in valid_source_ids:
                return match.group(0)

            return ""

        validated_answer = re.sub(
            citation_pattern,
            replace_invalid_citation,
            answer
        )

        return validated_answer.strip()

    @staticmethod
    def generate_ai_answer(prompt: str) -> str:
        try:
            answer = AIService.generate_response(prompt)

            if not answer or not answer.strip():
                raise ValueError("AI returned an empty response.")

            return answer.strip()

        except Exception as error:
            logger.exception("AI response generation failed: %s", error)
            raise RuntimeError(
                "Unable to generate an AI response. Please try again later."
            ) from error

    @staticmethod
    def get_relevant_chunks(
        question: str,
        project_id: int,
        top_k: int = 5
    ) -> list:
        """
        Safely retrieve relevant document chunks for a project.
        """

        try:
            chunks = ProjectAssistantService.retrieve_relevant_chunks(
                question=question,
                project_id=project_id,
                top_k=top_k
            )

            if not chunks:
                logger.info(
                    "No document chunks found for project_id=%s",
                    project_id
                )
                return []

            valid_chunks = []

            for chunk in chunks:
                if not isinstance(chunk, dict):
                    continue

                if not chunk.get("content"):
                    continue

                if not chunk.get("document_id"):
                    continue

                if not chunk.get("filename"):
                    continue

                if chunk.get("distance") is None:
                    continue

                valid_chunks.append(chunk)

            return valid_chunks

        except Exception as error:
            logger.exception(
                "Document retrieval failed for project_id=%s: %s",
                project_id,
                error
            )

            raise RuntimeError(
                "Unable to retrieve project documents. Please try again later."
            ) from error