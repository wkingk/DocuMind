"""PDF文档解析器"""
import fitz  # PyMuPDF
from pathlib import Path
from typing import Optional
from langchain_core.documents import Document
from .base_parser import BaseDocumentParser


class PDFParser(BaseDocumentParser):
    """PDF文档解析器 - 使用PyMuPDF"""

    def can_parse(self, file_path: Path) -> bool:
        """检查是否为PDF文件"""
        return file_path.suffix.lower() == '.pdf'

    def parse(self, file_path: Path) -> Optional[Document]:
        """
        解析PDF文档

        Args:
            file_path: PDF文件路径

        Returns:
            Document: 包含PDF文本内容的Document对象
        """
        try:
            text_content = []
            metadata_info = {}

            with fitz.open(str(file_path)) as doc:
                # 提取元数据
                metadata_info = {
                    "page_count": len(doc),
                    "pdf_title": doc.metadata.get("title", ""),
                    "pdf_author": doc.metadata.get("author", ""),
                    "pdf_subject": doc.metadata.get("subject", ""),
                    "pdf_creator": doc.metadata.get("creator", ""),
                }

                # 提取每页文本
                for page_num, page in enumerate(doc, 1):
                    text = page.get_text()
                    if text.strip():
                        text_content.append(f"--- Page {page_num} ---\n{text}")

            full_text = "\n\n".join(text_content)

            if not full_text.strip():
                return None

            return Document(
                page_content=full_text,
                metadata=self._create_metadata(file_path, metadata_info)
            )

        except Exception as e:
            print(f"Error parsing PDF {file_path}: {e}")
            return None
