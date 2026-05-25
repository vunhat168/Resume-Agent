from typing import Optional, Literal
from pydantic import BaseModel, Field
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from src.config import config
from src.config import QUERY_PARSING_PROMPT

class SearchIntent(BaseModel):
    technical_skill_search: str = Field(description="Core technical skills.")
    additional_skill_search: str = Field(description="Soft skills or peripheral skills.")
    domain_filter: Optional[Literal["BANKING", "IT"]] = Field(default=None)
    min_experience: Optional[float] = Field(default=None)

class QueryParsingAgent:
    def __init__(self, api_key):
        self.llm = ChatGoogleGenerativeAI(
            model=config.LLM_MODEL, 
            temperature=config.TEMPERATURE, 
            api_key=api_key
        ).with_structured_output(SearchIntent)

    def parse(self, user_query: str) -> SearchIntent:
        prompt = ChatPromptTemplate.from_messages([
            ("system", QUERY_PARSING_PROMPT),
            ("user", "{query}")
        ])
        chain = prompt | self.llm
        return chain.invoke({"query": user_query})