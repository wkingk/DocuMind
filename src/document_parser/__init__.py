"""解析器工厂 - 管理和创建文档解析器"""
from pathlib import Path
from typing import List, Optional
from langchain_core.documents import Document

from .base_parser import BaseDocumentParser
from .pdf_parser import PDFParser
from .word_parser import WordParser
from .excel_parser import ExcelParser
from .text_parser import TextParser


class DocumentParserFactory:
    """文档解析器工厂 - 自动选择合适的解析器"""

    def __init__(self):
        """初始化解析器列表"""
        self.parsers: List[BaseDocumentParser] = [
            PDFParser(),
            WordParser(),
            ExcelParser(),
            TextParser(),
        ]

    def get_supported_extensions(self) -> set:
        """
        获取所有支持的文件扩展名

        Returns:
            set: 支持的扩展名集合
        """
        extensions = {
            '.pdf', '.docx', '.xlsx', '.xls',
            '.txt', '.md', '.markdown', '.rst', '.csv'
        }
        return extensions

    def parse_document(self, file_path: Path) -> Optional[Document]:
        """
        解析文档 - 自动选择合适的解析器

        Args:
            file_path: 文档文件路径

        Returns:
            Document: 解析后的Document对象，失败返回None
        """
        file_path = Path(file_path)

        if not file_path.exists():
            print(f"Error: File not found: {file_path}")
            return None

        # 查找合适的解析器
        for parser in self.parsers:
            if parser.can_parse(file_path):
                return parser.parse(file_path)

        print(f"Error: No parser available for file: {file_path}")
        return None

    def can_parse(self, file_path: Path) -> bool:
        """
        检查是否能解析该文件

        Args:
            file_path: 文档文件路径

        Returns:
            bool: 是否能解析
        """
        file_path = Path(file_path)
        return file_path.suffix.lower() in self.get_supported_extensions()


# 全局解析器工厂实例
_parser_factory = None


def get_parser_factory() -> DocumentParserFactory:
    """获取全局解析器工厂实例"""
    global _parser_factory
    if _parser_factory is None:
        _parser_factory = DocumentParserFactory()
    return _parser_factory


def parse_document(file_path: Path) -> Optional[Document]:
    """
    便捷函数：解析文档

    Args:
        file_path: 文档文件路径

    Returns:
        Document: 解析后的Document对象
    """
    factory = get_parser_factory()
    return factory.parse_document(file_path)
