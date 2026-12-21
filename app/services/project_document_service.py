import re
import uuid

from pathlib import Path
from app.repositories.project_repository import ProjectRepository
from fastapi import HTTPException
from sqlalchemy.orm import Session

import chromadb
import fitz

from sentence_transformers import SentenceTransformer

from app.schemas.project_assistant import (
    ProjectDocumentUploadResponse
)

class ProjectDocumentService:
    STORAGE_DIR = Path("storage/project_documents")
    CHROMA_DIR = Path("storage/project_chroma")

    COLLECTION_NAME = "project_documents"

    EMBEDDING_MODEL = "all-MiniLM-L6-v2"

    CHUNK_SIZE = 1000
    CHUNK_OVERLAP = 150

    ALLOWED_EXTENSIONS = {".pdf", ".txt", ".md"}

    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

    _embedding_model = None
    _collection = None

    @classmethod
    def get_embedding_model(cls):

        if cls._embedding_model is None:
            cls._embedding_model = SentenceTransformer(
                cls.EMBEDDING_MODEL
            )

        return cls._embedding_model

    @classmethod
    def get_collection(cls):

        if cls._collection is None:

            cls.CHROMA_DIR.mkdir(
                parents=True,
                exist_ok=True
            )

            client = chromadb.PersistentClient(
                path=str(cls.CHROMA_DIR)
            )

            cls._collection = client.get_or_create_collection(
                name=cls.COLLECTION_NAME,
                metadata={"hnsw:space": "cosine"}
            )

        return cls._collection

    @staticmethod
    def extract_text(
        filename: str,
        file_content: bytes
    ) -> str:

        extension = Path(filename).suffix.lower()

        if extension == ".pdf":

            if not file_content.startswith(b"%PDF-"):
                raise ValueError("Invalid PDF file.")

            try:
                with fitz.open(
                    stream=file_content,
                    filetype="pdf"
                ) as pdf:

                    pages = [
                        page.get_text()
                        for page in pdf
                    ]

                text = "\n".join(pages)

            except Exception as exc:
                raise ValueError(
                    "Unable to extract text from PDF."
                ) from exc

        elif extension in {".txt", ".md"}:

            try:
                text = file_content.decode("utf-8")

            except UnicodeDecodeError as exc:
                raise ValueError(
                    "Document must use UTF-8 encoding."
                ) from exc

        else:
            raise ValueError(
                "Only PDF, TXT and Markdown files are supported."
            )

        text = text.strip()

        if not text:
            raise ValueError(
                "The uploaded document contains no readable text."
            )

        return text

    @classmethod
    def create_chunks(cls, text: str) -> list[str]:

        # Normalize unnecessary whitespace
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)

        chunks = []

        start = 0

        while start < len(text):

            end = min(
                start + cls.CHUNK_SIZE,
                len(text)
            )

            # Prefer ending at a word boundary
            if end < len(text):

                boundary = text.rfind(
                    " ",
                    start,
                    end
                )

                if boundary > start:
                    end = boundary

            chunk = text[start:end].strip()

            if chunk:
                chunks.append(chunk)

            if end >= len(text):
                break

            start = max(
                end - cls.CHUNK_OVERLAP,
                start + 1
            )

        return chunks

    @classmethod
    def process_document(
        cls,
        filename: str,
        file_content: bytes,
        project_id: int = 1,
        db: Session | None = None,
        user_id: int = 1
    ) -> ProjectDocumentUploadResponse:

        if db is not None:
            cls.verify_project_ownership(
                db=db,
                project_id=project_id,
                user_id=user_id
            )

        filename = ProjectDocumentService.validate_filename(filename)

        # 1. Validate filename
        original_filename = Path(filename).name

        extension = Path(original_filename).suffix.lower()

        if extension not in cls.ALLOWED_EXTENSIONS:
            raise ValueError(
                "Unsupported file format. "
                "Upload PDF, TXT or Markdown."
            )

        # 2. Validate file size
        if not file_content:
            raise ValueError("Uploaded file is empty.")

        if len(file_content) > cls.MAX_FILE_SIZE:
            raise ValueError(
                "File size cannot exceed 10 MB."
            )

        # 3. Generate unique document ID
        document_id = str(uuid.uuid4())

        # 4. Extract text
        extracted_text = cls.extract_text(
            original_filename,
            file_content
        )

        # 5. Split text into chunks
        chunks = cls.create_chunks(extracted_text)

        if not chunks:
            raise ValueError(
                "Unable to create document chunks."
            )

        # 6. Generate embeddings
        model = cls.get_embedding_model()

        embeddings = model.encode(
            chunks,
            normalize_embeddings=True
        ).tolist()

        # 7. Save original document
        cls.STORAGE_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        stored_filename = (
            f"{document_id}{extension}"
        )

        file_path = cls.STORAGE_DIR / stored_filename

        file_path.write_bytes(file_content)

        # 8. Store chunks in ChromaDB
        collection = cls.get_collection()

        collection.add(
            ids=[
                f"{document_id}_{index}"
                for index in range(len(chunks))
            ],
            documents=chunks,
            embeddings=embeddings,
            metadatas=[
                {
                    "document_id": document_id,
                    "filename": original_filename,
                    "chunk_id": index,
                    "project_id": project_id,
                }
                for index in range(len(chunks))
            ]
        )

        # 9. Return upload information
        return ProjectDocumentUploadResponse(
            document_id=document_id,
            project_id=project_id,
            filename=original_filename,
            total_chunks=len(chunks),
            message="Document processed and stored successfully."
        )


    @classmethod
    def list_documents(
        cls,
        project_id: int,
        db: Session,
        user_id: int
    ):
        cls.verify_project_ownership(
            db=db,
            project_id=project_id,
            user_id=user_id
        )

        collection = cls.get_collection()

        records = collection.get(
            where={"project_id": project_id},
            include=["metadatas"]
        )

        documents = {}

        for metadata in records.get("metadatas", []):
            if not metadata:
                continue

            document_id = metadata.get("document_id")

            if not document_id:
                continue

            if document_id not in documents:
                documents[document_id] = {
                    "document_id": document_id,
                    "filename": metadata.get("filename"),
                    "project_id": metadata.get("project_id"),
                    "total_chunks": 0
                }

            documents[document_id]["total_chunks"] += 1

        return list(documents.values())

    @classmethod
    def delete_document(
        cls,
        document_id: str,
        project_id: int,
        db: Session,
        user_id: int
    ):
        cls.verify_project_ownership(
            db=db,
            project_id=project_id,
            user_id=user_id
        )

        collection = cls.get_collection()

        records = collection.get(
            where={
                "$and": [
                    {"document_id": document_id},
                    {"project_id": project_id}
                ]
            },
            include=["metadatas"]
        )

        ids = records.get("ids", [])

        if not ids:
            raise ValueError("Document not found in this project.")

        collection.delete(ids=ids)

        for extension in cls.ALLOWED_EXTENSIONS:
            file_path = cls.STORAGE_DIR / f"{document_id}{extension}"

            if file_path.exists():
                file_path.unlink()
                break

        return {
            "document_id": document_id,
            "message": "Document deleted successfully."
        }

    @staticmethod
    def validate_filename(filename: str) -> str:
        """
        Validate and sanitize an uploaded filename.
        """

        if not filename or not filename.strip():
            raise ValueError("Filename cannot be empty.")

        filename = Path(filename).name

        if filename.startswith("."):
            raise ValueError("Hidden filenames are not allowed.")

        if not re.fullmatch(r"[A-Za-z0-9 _.-]+", filename):
            raise ValueError("Filename contains unsupported characters.")

        extension = Path(filename).suffix.lower()

        if extension not in ProjectDocumentService.ALLOWED_EXTENSIONS:
            raise ValueError("Unsupported document format.")

        return filename

    @staticmethod
    def verify_project_ownership(
        db: Session,
        project_id: int,
        user_id: int
    ):
        project = ProjectRepository.get_by_id(
            db=db,
            project_id=project_id,
            user_id=user_id
        )

        if project is None:
            raise ValueError("Project not found.")

        return project
