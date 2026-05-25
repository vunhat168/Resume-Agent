from typing import List, TypedDict, Optional
from langchain_core.documents import Document
from src.agents import SearchIntent

class AgentState(TypedDict):
    query: str                     
    intent: Optional[SearchIntent]    
    documents: List[Document]       