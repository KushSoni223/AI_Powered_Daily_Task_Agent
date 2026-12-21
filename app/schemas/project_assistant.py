from pydantic import Field, BaseModel

class ProjectDocumentUploadResponse(BaseModel):
    document_id: str
    filename: str
    total_chunks: int
    message: str
    project_id: int

class ProjectAssistantRequest(BaseModel):

    question: str = Field(
        min_length=3,
        max_length=5000
    )
    conversation_id: int = Field(default=1, gt=0)
    project_id: int = Field(default=1, gt=0)

    top_k: int = Field(
        default=5,
        ge=1,
        le=10
    )


class ProjectAssitantSource(BaseModel):
    source_id: str

    document_id: str

    filename: str

    chunk_id: int

    content: str

    distance: float

class ProjectAssistantResponse(BaseModel):
    question: str
    answer: str
    sources: list[ProjectAssitantSource]
    total_sources: int


class ProjectDocumentListItem(BaseModel):

    document_id: str

    filename: str

    total_chunks: int
    project_id: int

class ProjectDocumentListResponse(BaseModel):

    total_documents: int

    documents: list[ProjectDocumentListItem]
