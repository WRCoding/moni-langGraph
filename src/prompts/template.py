import os.path
from typing import Dict

from langchain_core.prompts import PromptTemplate

from src.config.logging_config import logger
from src.graph.state import MoniState

BASE_URL= os.path.dirname(__file__)

def get_prompt_template(name: str,  params: Dict[str, str] | None = None) -> list:
    file_path = f'{BASE_URL}/{name}.md'
    logger.info(f'Reading {file_path}, params: {params}')
    template = PromptTemplate.from_file(file_path)
    params = params or {}
    sys_prompt = template.format(**params)
    return [{'role':'system','content':sys_prompt}]

