"""Word文档解析器"""
from pathlib import Path
from typing import Optional
from docx import Document as DocxDocument
from langchain_core.documents import Document
from .base_parser import BaseDocumentParser


class WordParser(BaseDocumentParser):
    """Word文档解析器 - 支持.docx格式"""

    def can_parse(self, file_path: Path) -> bool:
        """检查是否为Word文档"""
        return file_path.suffix.lower() == '.docx'

    def parse(self, file_path: Path) -> Optional[Document]:
        """
        解析Word文档

        Args:
            file_path: Word文件路径

        Returns:
            Document: 包含Word文本内容的Document对象
        """
        try:
            doc = DocxDocument(str(file_path))

            # 提取段落文本
            paragraphs = []
            for para in doc.paragraphs:
                if para.text.strip():
                    paragraphs.append(para.text)

            # 提取表格文本
            tables_text = []
            for table_idx, table in enumerate(doc.tables, 1):
                table_rows = []
                for row in table.rows:
                    row_text = [cell.text.strip() for cell in row.cells]
                    table_rows.append(" | ".join(row_text))
                if table_rows:
                    tables_text.append(f"--- Table {table_idx} ---")
                    tables_text.extend(table_rows)

            # 组合所有内容
            full_text = "\n\n".join(paragraphs)
            if tables_text:
                full_text += "\n\n" + "\n".join(tables_text)

            if not full_text.strip():
                return None

            metadata = {
                "paragraph_count": len(paragraphs),
                "table_count": len(doc.tables)
            }

            return Document(
                page_content=full_text,
                metadata=self._create_metadata(file_path, metadata)
            )

        except Exception as e:
            print(f"Error parsing Word document {file_path}: {e}")
            return None
