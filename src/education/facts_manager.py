import json
import os
from typing import Dict, List, Optional


class EducationManager:
    """Manages conservation educational facts loaded from JSON data."""

    def __init__(self, data_path: str):
        self.data_path = data_path
        self.facts: List[Dict[str, str]] = []
        self.current_fact_index = 0
        self.load_data()

    def load_data(self) -> None:
        if os.path.exists(self.data_path):
            try:
                with open(self.data_path, "r", encoding="utf-8") as f:
                    self.facts = json.load(f)
            except Exception:
                self.facts = self._fallback_data()
        else:
            self.facts = self._fallback_data()

    def _fallback_data(self) -> List[Dict[str, str]]:
        return [
            {
                "id": 1,
                "topic": "Konservasi Badak",
                "text": "Badak jawa adalah salah satu mamalia terlangka di dunia dan membutuhkan perlindungan habitat ketat.",
            }
        ]

    def get_current_fact(self) -> Dict[str, str]:
        if not self.facts:
            return {"topic": "Edukasi", "text": "Tidak ada data."}
        return self.facts[self.current_fact_index % len(self.facts)]

    def advance_fact(self) -> Dict[str, str]:
        if self.facts:
            self.current_fact_index = (self.current_fact_index + 1) % len(self.facts)
        return self.get_current_fact()

    def reset(self) -> None:
        self.current_fact_index = 0
