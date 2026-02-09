"""RAG图的状态定义模块"""
from typing import List, TypedDict
from langchain_core.documents import Document


class RAGState(TypedDict):
    """RAG工作流的完整状态定义"""
    question: str
    documents: List[Document]
    context: str
    answer: str
