from langgraph.graph import StateGraph, END
from .state import AgentState
from src.agents.query_parsing_agent import QueryParsingAgent
from src.database import VectorDBManager
from src.config import config
from collections import defaultdict
from langsmith import traceable
from src.config import config
import os

LANGCHAIN_API_KEY = os.getenv("LANGCHAIN_API_KEY")
LANGCHAIN_TRACING_V2 = os.getenv("LANGCHAIN_TRACING_V2")
LANGCHAIN_ENDPOINT = os.getenv("LANGCHAIN_ENDPOINT")
LANGCHAIN_PROJECT = os.getenv("LANGCHAIN_PROJECT")

class SearchWorkflow:
    def __init__(self):
        self.parser = QueryParsingAgent(api_key=config.GOOGLE_API_KEY)
        self.db_manager = VectorDBManager()
        self.technical_vectorstore = self.db_manager.get_vectorstore(config.TECHNICAL_SKILL_COLLECTION_NAME)
        self.additional_vectorstore = self.db_manager.get_vectorstore(config.ADDITIONAL_SKILL_COLLECTION_NAME)

    @traceable(name="Parse Query Node")
    def parse_query_node(self, state: AgentState):
        intent = self.parser.parse(state["query"])
        return {"intent": intent}

    @traceable(name="Retrieve Node")
    def retrieve_node(self, state: AgentState):
        intent = state["intent"]
        technical_query = intent.technical_skill_search.strip()
        additional_query = intent.additional_skill_search.strip()
        
        if technical_query and not additional_query:
            docs = self.db_manager.search(
                vectorstore=self.technical_vectorstore,
                query=technical_query,
                top_k=5,
                domain_filter=intent.domain_filter,
                min_experience=intent.min_experience
            )
            return {"documents": docs}

        if additional_query and not technical_query:
            docs = self.db_manager.search(
                vectorstore=self.additional_vectorstore,
                query=additional_query,
                top_k=5,
                domain_filter=intent.domain_filter,
                min_experience=intent.min_experience
            )
            return {"documents": docs}

        if technical_query and additional_query:
            technical_results = self.db_manager.search(
                vectorstore=self.technical_vectorstore, 
                query=technical_query,
                top_k=10,
                domain_filter=intent.domain_filter,
                min_experience=intent.min_experience
            )
            
            additional_results = self.db_manager.search(
                vectorstore=self.additional_vectorstore, 
                query=additional_query,
                top_k=10,
                domain_filter=intent.domain_filter,
                min_experience=intent.min_experience
            )
            
            merged_docs = self._apply_rrf(technical_results, additional_results)
            return {"documents": merged_docs}
        
        return {"documents": []}
    
    @traceable(name="RRF Fusion Node")
    def _apply_rrf(self, list_a, list_b, k=60, top_n=5):
        scores = defaultdict(float)
        doc_map = {}

        for rank, doc in enumerate(list_a):
            doc_id = doc.metadata.get("source_file") 
            scores[doc_id] += 1 / (k + rank + 1)
            doc_map[doc_id] = doc

        for rank, doc in enumerate(list_b):
            doc_id = doc.metadata.get("source_file")
            scores[doc_id] += 1 / (k + rank + 1)
            if doc_id not in doc_map:
                doc_map[doc_id] = doc

        sorted_ids = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        
        return [doc_map[doc_id] for doc_id, score in sorted_ids[:top_n]]
    
    def build_graph(self):
        workflow = StateGraph(AgentState)

        workflow.add_node("parsing", self.parse_query_node)
        workflow.add_node("retrieval", self.retrieve_node)

        workflow.set_entry_point("parsing")
        workflow.add_edge("parsing", "retrieval")
        workflow.add_edge("retrieval", END)

        return workflow.compile()