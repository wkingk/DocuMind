"""RAG图构建器模块"""
from langgraph.graph import StateGraph, START, END
from src.graph.state import RAGState
from src.graph.nodes import RAGNodes


class RAGGraphBuilder:
    """RAG图的构建器"""

    def __init__(self, nodes: RAGNodes):
        self.nodes = nodes
        self.graph = StateGraph(RAGState)

    def build(self):
        """构建并编译RAG图"""
        self.graph.add_node("retrieve", self.nodes.get_retriever())
        self.graph.add_node("generate", self.nodes.get_generator())

        self.graph.add_edge(START, "retrieve")
        self.graph.add_edge("retrieve", "generate")
        self.graph.add_edge("generate", END)

        return self.graph.compile()

    def get_graph(self):
        """获取编译后的图"""
        return self.build()
