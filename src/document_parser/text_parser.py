"""文本文件解析器 - 支持.txt和.md"""
from pathlib import Path
from typing import Optional
from langchain_core.documents import Document
from .base_parser import BaseDocumentParser


class TextParser(BaseDocumentParser):
    """文本文件解析器"""

    SUPPORTED_EXTENSIONS = {'.txt', '.md', '.markdown', '.rst', '.csv'}

    def can_parse(self, file_path: Path) -> bool:
        """检查是否为支持的文本文件"""
        return file_path.suffix.lower() in self.SUPPORTED_EXTENSIONS

    def parse(self, file_path: Path) -> Optional[Document]:
        """
        解析文本文件

        Args:
            file_path: 文本文件路径

        Returns:
            Document: 包含文本内容的Document对象
        """
        try:
            # 尝试多种编码
            encodings = ['utf-8', 'gbk', 'gb2312', 'latin-1', 'cp1252']
            content = None
            used_encoding = None

            for encoding in encodings:
                try:
                    with open(file_path, 'r', encoding=encoding) as f:
                        content = f.read()
                        used_encoding = encoding
                    break
                except UnicodeDecodeError:
                    continue

            if content is None:
                print(f"Error: Could not decode file {file_path} with any supported encoding")
                return None

            if not content.strip():
                return None

            metadata = {
                "file_type": "text",
                "encoding": used_encoding
            }

            return Document(
                page_content=content,
                metadata=self._create_metadata(file_path, metadata)
            )

        except Exception as e:
            print(f"Error parsing text file {file_path}: {e}")
            return None
