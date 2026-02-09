"""Excel文档解析器"""
from pathlib import Path
from typing import Optional
import openpyxl
from langchain_core.documents import Document
from .base_parser import BaseDocumentParser


class ExcelParser(BaseDocumentParser):
    """Excel文档解析器 - 支持.xlsx格式"""

    def can_parse(self, file_path: Path) -> bool:
        """检查是否为Excel文件"""
        return file_path.suffix.lower() in ['.xlsx', '.xls']

    def parse(self, file_path: Path) -> Optional[Document]:
        """
        解析Excel文档

        Args:
            file_path: Excel文件路径

        Returns:
            Document: 包含Excel文本内容的Document对象
        """
        try:
            wb = openpyxl.load_workbook(str(file_path), data_only=True)

            all_sheets_content = []
            sheet_names = []

            for sheet_name in wb.sheetnames:
                sheet = wb[sheet_name]
                sheet_names.append(sheet_name)

                # 提取工作表内容
                rows_content = []
                for row in sheet.iter_rows():
                    row_values = []
                    for cell in row:
                        if cell.value is not None:
                            row_values.append(str(cell.value))
                    if row_values:
                        rows_content.append(" | ".join(row_values))

                if rows_content:
                    all_sheets_content.append(f"--- Sheet: {sheet_name} ---")
                    all_sheets_content.extend(rows_content)

            full_text = "\n".join(all_sheets_content)

            if not full_text.strip():
                return None

            metadata = {
                "sheet_count": len(wb.sheetnames),
                "sheet_names": sheet_names
            }

            return Document(
                page_content=full_text,
                metadata=self._create_metadata(file_path, metadata)
            )

        except Exception as e:
            print(f"Error parsing Excel file {file_path}: {e}")
            return None
