"""RAG图的节点定义模块"""
from typing import List
from langchain_core.documents import Document
from src.retrieval.vector_store import VectorStoreManager
from src.generation.generator import GeneratorNode


class RAGNodes:
    """RAG图的节点集合"""

    def __init__(self, vector_store_manager: VectorStoreManager, k: int = 4):
        self.vector_store_manager = vector_store_manager
        self.generator_node = GeneratorNode()
        self.retriever = self._create_retriever(k)
        self.generator = self._create_generator()

    def _create_retriever(self, k: int):
        """创建检索节点函数"""
        def retrieve(state: dict) -> dict:
            question = state["question"]
            documents = self.vector_store_manager.search(question, k=k)

            context = "\n\n".join([
                f"文档 {i+1}:\n{doc.page_content}"
                for i, doc in enumerate(documents)
            ])

            return {
                "question": question,
                "documents": documents,
                "context": context
            }
        return retrieve

    def _create_generator(self) -> callable:
        """创建生成节点函数"""
        def generate(state: dict) -> dict:
            return self.generator_node(state)
        return generate

    def get_retriever(self) -> callable:
        """获取检索节点函数"""
        return self.retriever

    def get_generator(self) -> callable:
        """获取生成节点函数"""
        return self.generator
