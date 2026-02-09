"""向量存储管理模块 - 使用ChromaDB进行文档检索"""
import os
import json
from typing import List, Optional
from langchain_core.documents import Document
from langchain_core.vectorstores import VectorStore
from src.config import VECTOR_STORE_PATH


class SimpleFileVectorStore:
    """基于关键词的简单向量存储 - 使用JSON文件持久化"""

    def __init__(self, persist_directory: str = None):
        self.persist_directory = persist_directory or VECTOR_STORE_PATH
        self.documents_file = os.path.join(self.persist_directory, "documents.json")
        self.documents: List[Document] = []
        os.makedirs(self.persist_directory, exist_ok=True)
        self._load()

    def _load(self):
        """从文件加载文档"""
        if os.path.exists(self.documents_file):
            try:
                with open(self.documents_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                self.documents = [
                    Document(page_content=doc['page_content'], metadata=doc['metadata'])
                    for doc in data
                ]
            except (json.JSONDecodeError, IOError):
                self.documents = []
        else:
            self.documents = []

    def _save(self):
        """保存文档到文件"""
        data = [
            {'page_content': doc.page_content, 'metadata': doc.metadata}
            for doc in self.documents
        ]
        with open(self.documents_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def add_documents(self, documents: List[Document]) -> List[str]:
        """添加文档"""
        self.documents.extend(documents)
        self._save()
        return [str(i) for i in range(len(self.documents) - len(documents), len(self.documents))]

    def search(self, query: str, k: int = 4) -> List[Document]:
        """搜索文档"""
        if not self.documents:
            return []

        query_words = set(query.lower().split())
        scores = {}

        for i, doc in enumerate(self.documents):
            doc_words = set(doc.page_content.lower().split())
            score = len(query_words & doc_words)
            if score > 0:
                scores[i] = score

        sorted_indices = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        top_indices = [idx for idx, _ in sorted_indices[:k]]

        return [self.documents[idx] for idx in top_indices] if top_indices else []

    def clear(self):
        """清空"""
        self.documents = []
        if os.path.exists(self.documents_file):
            os.remove(self.documents_file)

    def get_stats(self) -> dict:
        """获取统计"""
        return {
            "document_count": len(self.documents),
            "persist_directory": self.persist_directory,
            "storage_type": "SimpleFile"
        }


class VectorStoreManager:
    """使用SimpleFileVectorStore管理向量存储"""

    def __init__(self, persist_directory: str = None):
        self.persist_directory = persist_directory or VECTOR_STORE_PATH
        self.vector_store = SimpleFileVectorStore(self.persist_directory)

    def create_store(self):
        """创建向量存储"""
        self.vector_store = SimpleFileVectorStore(self.persist_directory)
        return self.vector_store

    def add_documents(self, documents: List[Document]) -> List[str]:
        """向向量存储添加文档"""
        return self.vector_store.add_documents(documents)

    def search(self, query: str, k: int = 4) -> List[Document]:
        """根据查询检索相似文档"""
        return self.vector_store.search(query, k=k)

    def search_with_scores(self, query: str, k: int = 4, score_threshold: float = 0.5):
        """检索相似文档并返回相似度分数"""
        docs = self.vector_store.search(query, k=k)
        return [(doc, 1.0) for doc in docs]

    def get_store(self):
        """获取当前向量存储实例"""
        return self.vector_store

    def setup_with_documents(self, documents: List[Document]):
        """初始化向量存储并添加文档"""
        self.vector_store = SimpleFileVectorStore(self.persist_directory)
        self.vector_store.add_documents(documents)
        return self.vector_store

    def clear(self):
        """清空向量存储"""
        self.vector_store.clear()

    def get_stats(self) -> dict:
        """获取存储统计信息"""
        return self.vector_store.get_stats()


class SimpleVectorStoreManager:
    """简化版向量存储管理器 - 已废弃，请使用VectorStoreManager"""

    def __init__(self):
        self.vector_store = None
        self.documents: List[Document] = []

    def create_store(self):
        """创建内存向量存储"""
        from langchain_community.embeddings import HuggingFaceEmbeddings
        from langchain_core.vectorstores import InMemoryVectorStore

        embeddings = HuggingFaceEmbeddings(
            model_name="BAAI/bge-small-zh-v1.5",
            model_kwargs={'device': 'cpu'}
        )

        self.vector_store = InMemoryVectorStore(embedding=embeddings)
        return self.vector_store

    def add_documents(self, documents: List[Document]) -> List[str]:
        """添加文档"""
        if self.vector_store is None:
            self.vector_store = self.create_store()

        self.documents.extend(documents)
        return self.vector_store.add_documents(documents)

    def search(self, query: str, k: int = 4) -> List[Document]:
        """检索文档"""
        if self.vector_store is None:
            raise ValueError("向量存储未初始化")
        return self.vector_store.similarity_search(query, k=k)

    def setup_with_documents(self, documents: List[Document]):
        """初始化并添加文档"""
        self.vector_store = self.create_store()
        self.documents = documents.copy()
        self.add_documents(documents)

    def get_stats(self) -> dict:
        """获取统计"""
        return {
            "document_count": len(self.documents),
            "storage_type": "InMemory"
        }
