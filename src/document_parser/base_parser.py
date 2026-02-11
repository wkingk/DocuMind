"""Document Parser Base Class - Defines Common Interface"""
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional
from langchain_core.documents import Document


class BaseDocumentParser(ABC):
    """Document Parser Base Class"""

    @abstractmethod
    def parse(self, file_path: Path) -> Optional[Document]:
        """
        Parse document file

        Args:
            file_path: Path to the document file

        Returns:
            Document: LangChain Document object, returns None if parsing fails
        """
        pass

    @abstractmethod
    def can_parse(self, file_path: Path) -> bool:
        """
        Check if this parser can handle the file

        Args:
            file_path: Path to the document file

        Returns:
            bool: Whether this parser can handle the file
        """
        pass

    def _create_metadata(self, file_path: Path, extra_metadata: dict = None) -> dict:
        """
        Create document metadata

        Args:
            file_path: Path to the file
            extra_metadata: Additional metadata

        Returns:
            dict: Metadata dictionary
        """
        from datetime import datetime

        metadata = {
            "source": str(file_path),
            "file_name": file_path.name,
            "absolute_path": str(file_path.absolute()),
            "file_extension": file_path.suffix.lower(),
            "file_size": file_path.stat().st_size,
            "ingested_at": datetime.now().isoformat()
        }

        if extra_metadata:
            metadata.update(extra_metadata)

        return metadata
