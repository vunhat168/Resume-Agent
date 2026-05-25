import logging
from typing import Literal
from pydantic import BaseModel, Field
from typing import List, Optional
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from src.config import config, EXTRACTION_PROMPT

class Candidate(BaseModel):
    current_role: str = Field(description="The latest job title")
    domain: Literal["IT", "BANKING"] = Field(description="Must be IT or BANKING")
    experience_years: float = Field(description="Total years of professional experience")
    
    technical_skills_summary: str = Field(
        description="A cohesive paragraph summarizing core technical expertise, primary tools, and professional strengths."
    )
    additional_skills_summary: str = Field(
        description="A concise summary of skills from other domains (not soft skillskill), which not directly related to the current industry. If there are no additional skills, return no additional skill."
    )

class ExtractionAgent:
    def __init__(self, api_key: str):
        self.llm = model = ChatGoogleGenerativeAI(
            model=config.LLM_MODEL, 
            temperature=config.TEMPERATURE, 
            api_key=api_key
        ).with_structured_output(Candidate)
        
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", EXTRACTION_PROMPT),
            ("user", "{raw_text}")
        ])
        
        self.chain = self.prompt | self.llm

    def extract(self, raw_text: str, domain: str):
        return self.chain.invoke({
            "raw_text": raw_text,
            "domain": domain
        })