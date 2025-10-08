import os
from pathlib import Path
from typing import Dict, Any, Literal

import yaml
from langchain_core.language_models import BaseChatModel
from langchain_openai import ChatOpenAI

LLMType = Literal["intent", "extract", "normal", "expense"]

def get_conf_by_key(key: str) -> str | Dict[str, str]:
    file_path = _get_config_file_path()
    keys = key.split(".")
    conf = yaml.load(open(file_path), Loader=yaml.SafeLoader)
    if not os.path.exists(file_path):
        raise FileNotFoundError(file_path)
    with open(file_path, "r") as f:
        conf = yaml.safe_load(f)
    if len(keys) == 1:
        return conf[key.upper()]
    else:
        return conf[keys[0].upper()][keys[1]]

def get_llm_by_type(llm_type: LLMType) -> BaseChatModel:
    file_path = _get_config_file_path()
    if not os.path.exists(file_path):
        raise FileNotFoundError(file_path)
    with open(file_path, "r") as f:
        conf = yaml.safe_load(f)

    return _create_llm_use_conf(llm_type, conf)

def _get_config_file_path() -> str:
    return str((Path(__file__).parent.parent.parent / "conf.yaml").resolve())



def _create_llm_use_conf(llm_type: LLMType, conf: Dict[str, Any]) -> BaseChatModel:
    llm_conf = conf.get(llm_type.upper(), {})
    base_conf = conf.get("BASE_AI", {})
    if not isinstance(llm_conf, dict) and not isinstance(base_conf, dict):
        raise ValueError(f"Invalid LLM configuration for {llm_type}: {llm_conf}")
    if not llm_conf or not base_conf:
        raise ValueError(f"No configuration found for LLM type: {llm_type}")

    merge_conf = {**llm_conf, **base_conf}
    return ChatOpenAI(**merge_conf)