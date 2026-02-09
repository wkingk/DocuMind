"""文档解析器基类 - 定义通用接口"""
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional
from langchain_core.documents import Document


class BaseDocumentParser(ABC):
    """文档解析器基类"""

    @abstractmethod
    def parse(self, file_path: Path) -> Optional[Document]:
        """
        解析文档文件

        Args:
            file_path: 文档文件路径

        Returns:
            Document: LangChain Document对象，解析失败返回None
        """
        pass

    @abstractmethod
    def can_parse(self, file_path: Path) -> bool:
        """
        检查是否能解析该文件

        Args:
            file_path: 文档文件路径

        Returns:
            bool: 是否能解析
        """
        pass

    def _create_metadata(self, file_path: Path, extra_metadata: dict = None) -> dict:
        """
        创建文档元数据

        Args:
            file_path: 文件路径
            extra_metadata: 额外元数据

        Returns:
            dict: 元数据字典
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
