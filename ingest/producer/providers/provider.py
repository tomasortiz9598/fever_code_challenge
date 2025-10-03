from typing import List

import requests

from ingest.models import BasePlanIn
from ingest.producer.providers.base import BaseProvider
from ingest.producer.providers.xml_document import XMLDocument


class Provider(BaseProvider):
    def __init__(self, url: str, timeout_s: float = 10.0):
        self.url = url
        self.timeout_s = timeout_s

    def request_events(self) -> str:
        response = requests.get(f"{self.url}/api/events", timeout=self.timeout_s)
        response.raise_for_status()
        return response.text

    def parse_events(self, xml_text: str) -> List[BasePlanIn]:
        doc = XMLDocument(xml_text)
        return doc.to_base_plans()

    def fetch_base_plans(self) -> List[BasePlanIn]:
        xml_text = self.request_events()
        return self.parse_events(xml_text)
        
