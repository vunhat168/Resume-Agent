# AI-Powered Recruitment Assistant (Resume Agent)

## 📌 Project Overview
This project is an intelligent recruitment assistant designed to automate the classification and retrieval of candidates. Moving beyond traditional Keyword Search, the system leverages **Generative AI** for deep domain-specific understanding and **Semantic Search** to identify the most relevant talent.

## 🚀 Technology Stack
* **Frontend:** [Streamlit]
* **AI Framework:** [LangChain] & [LangGraph]
* **LLM:** [Google Gemini 3.5 Flash]
* **Vector Database:** [Qdrant]
* **Data Processing:** PyMuPDF/pdfplumber for text PDFPDF and Pytesseract for scanned PDF.

## 🏗️ Implementation Approach

### 1. PDF Processing (Text & Scanned)
To handle the variety of CV formats provided by candidates, the system implements a hybrid extraction strategy:

* **Text Extraction:** The system first attempts to extract embedded text layers using `PyMuPDF`. This is the primary path for modern, digitally-generated PDFs.
* **OCR Fallback (for Scanned CVs):** If the PDF is identified as an image-based or scanned document (no selectable text), the system triggers an OCR pipeline using Pytesseract.

### 2. Extraction StageStage
The system is engineered to interpret candidate data within a specific industrial context (e.g., IT or Banking). Based on the target domain selected by the recruiter, the LLM extract these information from the resume:
    * *Current role:* The most recent or relevant professional title.
    * *Experience_years:* Total years of experience, normalized into a numerical format for filtering.
    * *Technical Skills Summary:* Core expertise and tools strictly relevant to the chosen industry.
    * *Additional Skills Summary:* Transferable skills, soft skills, or experience from unrelated sectors.

### 3. Vector Storage
The system use two differnt vectordatabase: One embedded the technical skill and the other embedded the additional skill
* **Technical Skill Collection:** Stores vector representations of core professional expertise.
* **Additional SKill Collection:** Stores vector representations of auxiliary and transferable skills.
This separation allows the system to weigh professional depth and general versatility independently.

### 3. Intelligent Search via LangGraph
The search engine is implemented as a state-aware workflow using LangGraph, transforming natural language queries into precise, filtered candidates.
1.  **Query Parsing Agent:** 
When a user submits a query (e.g., "Find a Senior Java Dev with banking experience and leadership skills"), the Query Parsing Agent (LLM) extracts four key parameters to drive the retrieval engine:
    * *tecnical_query:* The semantic representation of hard skills (e.g., "Java Development, Spring Boot, Microservices"). This is used for vector search in the Technical Skills collection.
    * *additional_query:* The semantic representation of soft skills or contextual experience (e.g., "Team leadership, Agile management"). This targets the Additional Skills collection.
    * *domain_filter:* A strict categorical filter (e.g., IT or BANKING) to ensure the candidate matches the industrial vertical.
    * *min_experience:* An integer threshold used for numerical metadata filtering.
2.  **Retrieval & Fusion Logic:** 
To achieve the highest precision, the system employs hybrid search combining:
    * **Semantic Search:** Understanding the context and synonyms of the candidate's profile.
    * **BM25 Search:** Ensuring exact keyword matching for specific technologies or certifications.

The system will retrieve candidate info based on the detected query from the query parsing agent:
* **Single-skill Search:** If only one skill type (technical or additional) is detected, a single targeted vector search is performed with metadata filtering (Technical Skill Collection or Additional SKill Collection) and deliver the result to user.
* **Both-skill Search:** If both are present(technical and additional), the system will retrieve from the Technical Skill Collection base on technical_query and retrieve from the Additional SKill Collection base on additional_query then it go to RRF Ranking step.
* **RRF Ranking:** Results are merged using **Reciprocal Rank Fusion (RRF)**, which re-ranks candidates based on their performance across both collections, ensuring a holistic match for the recruiter.