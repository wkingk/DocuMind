"""RAG系统主入口模块"""
from typing import List
from langchain_core.documents import Document
from src.retrieval.vector_store import VectorStoreManager
from src.graph.nodes import RAGNodes
from src.graph.builder import RAGGraphBuilder


class RAGSystem:
    """基于LangGraph的完整RAG系统"""

    def __init__(self, documents: List[Document] = None, k: int = 4):
        self.vector_store_manager = VectorStoreManager()
        self.k = k

        if documents:
            self.vector_store_manager.setup_with_documents(documents)

        self.nodes = RAGNodes(self.vector_store_manager, k=k)
        self.graph_builder = RAGGraphBuilder(self.nodes)
        self.graph = self.graph_builder.get_graph()

    def add_documents(self, documents: List[Document]):
        """向向量存储添加文档"""
        self.vector_store_manager.add_documents(documents)

    def query(self, question: str) -> str:
        """查询RAG系统"""
        result = self.graph.invoke({"question": question})
        return result["answer"]

    def get_retrieved_documents(self, question: str) -> List[Document]:
        """获取问题的检索文档"""
        result = self.graph.invoke({"question": question})
        return result["documents"]

    def run(self, question: str) -> dict:
        """运行完整的RAG流程并返回所有结果"""
        return self.graph.invoke({"question": question})


def create_rag_system(documents: List[Document] = None, k: int = 4) -> RAGSystem:
    """工厂函数 - 创建RAG系统实例"""
    return RAGSystem(documents=documents, k=k)
