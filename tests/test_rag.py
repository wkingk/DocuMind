"""RAG系统单元测试"""
import pytest
from langchain_core.documents import Document


def test_rag_system_creation():
    """测试RAG系统初始化"""
    from src.main import create_rag_system

    rag = create_rag_system()
    assert rag is not None


def test_rag_with_documents():
    """测试带文档的RAG系统"""
    from src.main import create_rag_system

    documents = [
        Document(page_content="Python是一种编程语言。"),
        Document(page_content="LangGraph是一个用于构建智能体应用的框架。"),
        Document(page_content="RAG代表检索增强生成。"),
    ]

    rag = create_rag_system(documents=documents)
    assert rag is not None


def test_vector_store_manager():
    """测试向量存储管理器"""
    from src.retrieval.vector_store import VectorStoreManager

    manager = VectorStoreManager()
    store = manager.create_store()
    assert store is not None


def test_add_documents():
    """测试添加文档功能"""
    from src.main import create_rag_system

    documents = [
        Document(page_content="测试文档1"),
        Document(page_content="测试文档2"),
    ]

    rag = create_rag_system()
    rag.add_documents(documents)
    assert rag is not None


def test_graph_builder():
    """测试图构建器"""
    from src.retrieval.vector_store import VectorStoreManager
    from src.graph.nodes import RAGNodes
    from src.graph.builder import RAGGraphBuilder

    manager = VectorStoreManager()
    nodes = RAGNodes(manager)
    builder = RAGGraphBuilder(nodes)
    graph = builder.get_graph()

    assert graph is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
