import os
import json
import logging
from config import config
from utils.pdf_loader import get_pdf_text 
from agents.extraction_agent import ResumeAgent

logger = logging.getLogger("Extracting ")

def information_extract(root_path: str, output_file: str):
    agent = ResumeAgent()
    data = []
    for file in sorted(os.listdir(root_path)):
        file_path = os.path.join(root_path, file)
        content = get_pdf_text(file_path)
        
        if content.strip():
            try:
                result = agent.extract(content)
                result_dict = result.model_dump()
                result_dict["source_file"] = file
                data.append(result_dict)
                
            except Exception as e:
                logger.error(f"Failed to process {file}: {e}")
                continue 
        else:
            logger.warning(f"Empty content in file: {file}")

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)