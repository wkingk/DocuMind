"""检索节点模块 - RAG图中的检索组件"""
from typing import List, TypedDict
from langchain_core.documents import Document
from src.retrieval.vector_store import VectorStoreManager


class RetrieverState(TypedDict):
    """检索节点的状态定义"""
    question: str
    documents: List[Document]
    context: str


class RetrieverNode:
    """负责根据用户问题检索相关文档的节点"""

    def __init__(self, vector_store_manager: VectorStoreManager, k: int = 4):
        self.vector_store = vector_store_manager
        self.k = k

    def __call__(self, state: RetrieverState) -> RetrieverState:
        """根据问题检索相关文档并构建上下文"""
        question = state["question"]
        documents = self.vector_store.search(question, k=self.k)

        context = "\n\n".join([
            f"文档 {i+1}:\n{doc.page_content}"
            for i, doc in enumerate(documents)
        ])

        return {
            "question": question,
            "documents": documents,
            "context": context
        }
