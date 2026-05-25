from typing import List, Optional
from langchain_qdrant import QdrantVectorStore, RetrievalMode
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_qdrant import FastEmbedSparse
from qdrant_client import QdrantClient, models
from langchain_core.documents import Document
from src.config import config

class VectorDBManager:
    def __init__(self):
        self.embedding_model = HuggingFaceEmbeddings(model_name=config.EMBEDDING_MODEL)
        self.sparse_embeddings = FastEmbedSparse(model_name=config.SPARSE_EMBEDDING_MODEL)

        self.client = QdrantClient(
            url=config.QDRANT_URL,
            api_key=config.QDRANT_API_KEY
        )

    def get_vectorstore(self, collection_name: str):
        return QdrantVectorStore(
            client=self.client,
            collection_name=collection_name,
            embedding=self.embedding_model,
            sparse_embedding=self.sparse_embeddings,
            retrieval_mode=RetrievalMode.HYBRID
        )
    
    def upload_documents(self, collection_name: str, documents: List[Document]):
        return QdrantVectorStore.from_documents(
            documents, 
            self.embedding_model, 
            sparse_embedding=self.sparse_embeddings,
            retrieval_mode=RetrievalMode.HYBRID,
            url=config.QDRANT_URL, 
            api_key=config.QDRANT_API_KEY,
            collection_name=collection_name,
            distance=models.Distance.COSINE
        )

    def search(self, vectorstore: QdrantVectorStore, query: str, top_k: int = 5, 
               domain_filter: Optional[str] = None, min_experience: Optional[float] = None) -> List[Document]:
        search_kwargs = {"k": top_k}
        must_conditions = []
        if domain_filter:
            must_conditions.append(
                models.FieldCondition(
                    key="metadata.domain",
                    match=models.MatchValue(value=domain_filter),
                )
            )
        if min_experience is not None:
            must_conditions.append(
                models.FieldCondition(
                    key="metadata.experience_years",
                    range=models.Range(gte=min_experience) 
                )
            )
        if must_conditions:
            search_kwargs["filter"] = models.Filter(must=must_conditions)

        return vectorstore.similarity_search(query, **search_kwargs)