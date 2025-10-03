from abc import ABC, abstractmethod
from typing import List

from ingest.models import BasePlanIn


class BaseProvider(ABC):
    @abstractmethod
    def fetch_base_plans(self) -> List[BasePlanIn]:
        raise NotImplementedError
