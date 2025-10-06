import os.path
from datetime import datetime
from pathlib import Path
from threading import Lock

from pydantic import BaseModel


class SequenceData(BaseModel):
    date: str
    sequence: int
    # def __init__(self, date: str, sequence: int):
    #     self.date = date
    #     self.sequence = sequence

class IdGenerator:
    _STORAGE_FILE = f'{Path(__file__).resolve().parent.parent.parent}/id_sequence.json'
    _DATE_FORMAT = "%Y%m%d"
    _PREFIX = "EX"
    _lock = Lock()

    @classmethod
    def _load_sequence_data(cls) -> SequenceData | None:
        import os
        if not os.path.exists(cls._STORAGE_FILE):
            from src.config.logging_config import logger
            logger.info(f"No id_sequence.json file found at {cls._STORAGE_FILE}")
            return None
        with open(cls._STORAGE_FILE, 'r') as f:
            import json
            return SequenceData(**json.load(f))

    @classmethod
    def _save_sequence_data(cls, sequence_data: SequenceData | None) -> None:
        if not sequence_data:
            return
        with open(cls._STORAGE_FILE, 'w') as f:
            f.write(sequence_data.model_dump_json(indent=4))

    @classmethod
    def _get_current_date(cls) -> str:
        return datetime.now().strftime(cls._DATE_FORMAT)


    @classmethod
    def generate_id(cls) -> str:
        """线程安全的ID生成函数"""
        with cls._lock:
            data = cls._load_sequence_data()
            today = cls._get_current_date()

            if data and data.date == today:
                seq = data.sequence + 1
            else:
                seq = 1

            if seq > 9999:
                raise RuntimeError("当日序号已超过9999")

            # 持久化保存
            cls._save_sequence_data(SequenceData(date=today, sequence=seq))

            return f"{cls._PREFIX}{today}{seq:04d}"

if __name__ == '__main__':
    print(IdGenerator.generate_id())