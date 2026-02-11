"""基于关键词的RAG系统 - 使用LLM生成答案"""
from typing import List, Tuple
from langchain_core.documents import Document


class KeywordRAGSystem:
    """基于关键词匹配的简单RAG系统"""

    def __init__(self, use_llm: bool = True):
        self.documents: List[Document] = []
        self.index: dict = {}
        self.use_llm = use_llm
        self.generator = None
        
        if use_llm:
            try:
                from src.generation.generator import GeneratorNode
                self.generator = GeneratorNode()
            except Exception as e:
                print(f"⚠️  LLM加载失败: {e}")
                self.use_llm = False

    def add_documents(self, documents: List[Document]):
        """添加文档并建立索引"""
        for doc in documents:
            self.documents.append(doc)
            # 建立关键词索引
            words = doc.page_content.lower().split()
            for word in set(words):
                if len(word) > 2:
                    if word not in self.index:
                        self.index[word] = []
                    self.index[word].append(doc.page_content)

    def retrieve(self, query: str, k: int = 4) -> List[Document]:
        """检索相关文档"""
        query_words = query.lower().split()
        scores = {}

        for i, doc in enumerate(self.documents):
            doc_text = doc.page_content.lower()
            score = sum(1 for word in query_words if word in doc_text)
            if score > 0:
                scores[i] = score

        sorted_indices = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        top_indices = [idx for idx, _ in sorted_indices[:k]]
        top_docs = [self.documents[idx] for idx in top_indices]

        return top_docs if top_docs else self.documents[:min(k, len(self.documents))]

    def generate(self, question: str, context_docs: List[Document]) -> str:
        """使用LLM生成回答"""
        if not context_docs:
            return "抱歉，我没有找到相关信息。"

        # 构建上下文
        context_parts = []
        for i, doc in enumerate(context_docs, 1):
            source = doc.metadata.get('source', '未知来源')
            context_parts.append(f"文档{i}（来源：{source}）：\n{doc.page_content}")
        
        context = "\n\n---\n\n".join(context_parts)

        # 使用LLM生成答案
        if self.use_llm and self.generator:
            try:
                from src.generation.generator import GenerationState
                
                state = GenerationState(
                    question=question,
                    context=context,
                    documents=context_docs,
                    answer=""
                )
                
                result = self.generator(state)
                answer = result.get("answer", "")
                
                # 如果answer是None或空，使用fallback
                if answer is None or (isinstance(answer, str) and not answer.strip()):
                    return self._fallback_generate(question, context_docs, context)
                
                if isinstance(answer, str) and not answer.startswith("["):
                    return answer
                else:
                    # LLM返回错误或空，使用备用方案
                    return self._fallback_generate(question, context_docs, context)
            except Exception as e:
                print(f"⚠️  LLM生成失败: {e}")
                return self._fallback_generate(question, context_docs, context)
        else:
            # 不使用LLM时使用备用方案
            return self._fallback_generate(question, context_docs, context)

    def _fallback_generate(self, question: str, context_docs: List[Document], context: str) -> str:
        """备用生成方案 - 从文档中智能查找答案"""
        question_lower = question.lower()
        
        # 提取问题中的关键实体
        keywords = [word for word in question_lower.split() if len(word) > 1]
        
        # 遍历文档查找最相关的段落
        best_matches = []
        
        for doc in context_docs:
            lines = doc.page_content.split('\n')
            doc_scores = []
            
            for i, line in enumerate(lines):
                line_stripped = line.strip()
                if not line_stripped:
                    continue
                    
                line_lower = line_stripped.lower()
                score = 0
                
                # 计算关键词匹配分数
                for keyword in keywords:
                    if keyword in line_lower:
                        score += 2
                
                # 如果这一行包含答案指示符，增加分数
                if any(indicator in line for indicator in ['：', ':', '（', '(']):
                    score += 1
                
                # 如果匹配度足够高，保存这一行及其后续行（通常答案在下一行）
                if score >= 2:
                    # 获取当前行和下一行（答案通常在标签行的下一行）
                    context_lines = [line_stripped]
                    if i + 1 < len(lines) and lines[i + 1].strip():
                        context_lines.append(lines[i + 1].strip())
                    doc_scores.append((score, '\n'.join(context_lines)))
            
            # 保存该文档的最高分匹配
            if doc_scores:
                doc_scores.sort(key=lambda x: x[0], reverse=True)
                best_matches.append((doc_scores[0][0], doc_scores[0][1], doc.metadata.get('source', 'unknown')))
        
        # 按分数排序并返回最佳匹配
        if best_matches:
            best_matches.sort(key=lambda x: x[0], reverse=True)
            top_answer = best_matches[0]
            return f"根据文档《{top_answer[2]}》：\n\n{top_answer[1]}"
        
        # 如果没有找到好的匹配，尝试查找包含"主管"等关键词的行及其答案
        for doc in context_docs:
            lines = doc.page_content.split('\n')
            for i, line in enumerate(lines):
                line_stripped = line.strip()
                # 查找可能包含答案的行（包含"主管"、"经理"、"领导"等）
                if any(keyword in line_stripped for keyword in ['主管', '经理', '领导', '签字', '负责人']):
                    if len(line_stripped) > 5:  # 避免太短的行
                        # 获取标签行和可能的答案行（下一行）
                        answer_lines = [line_stripped]
                        if i + 1 < len(lines) and lines[i + 1].strip():
                            next_line = lines[i + 1].strip()
                            # 如果下一行不是标题或标签，就是答案
                            if not any(indicator in next_line for indicator in ['.', '、', '（', '(']):
                                answer_lines.append(next_line)
                        return f"根据文档《{doc.metadata.get('source', 'unknown')}》：\n\n" + '\n'.join(answer_lines)
        
        # 如果还是找不到，返回文档摘要
        return f"根据检索到的 {len(context_docs)} 篇文档，找到以下相关内容：\n\n" + \
               "\n".join([f"• {doc.metadata.get('source', 'unknown')}" for doc in context_docs[:3]])

    def query(self, question: str) -> Tuple[str, List[Document]]:
        """查询"""
        docs = self.retrieve(question)
        answer = self.generate(question, docs)
        return answer, docs

    def get_stats(self) -> dict:
        """获取统计"""
        return {
            "document_count": len(self.documents),
            "storage_type": "KeywordIndex+LLM" if self.use_llm else "KeywordIndex"
        }


def main():
    print("=" * 60)
    print("关键词版RAG系统")
    print("=" * 60)

    sample_documents = [
        Document(
            page_content="""Python是一种高级解释型编程语言，以其清晰的语法和可读性而闻名。
            它支持多种编程范式，包括过程式、面向对象和函数式编程。
            Python广泛应用于Web开发、数据科学、机器学习和自动化领域。""",
            metadata={"source": "python_info.txt"}
        ),
        Document(
            page_content="""LangGraph是一个用于构建有状态、多智能体应用程序的框架。
            它扩展了LangChain，使用图来创建复杂的工作流。
            主要特性包括持久化、流式传输和人机交互能力。""",
            metadata={"source": "langgraph_info.txt"}
        ),
        Document(
            page_content="""RAG（检索增强生成）是一种通过外部知识增强大语言模型的技术。
            它结合了相关文档检索和生成模型，以产生更准确的回答。
            RAG有助于减少幻觉现象。""",
            metadata={"source": "rag_info.txt"}
        ),
    ]

    print("\n正在初始化RAG系统...")
    rag = KeywordRAGSystem(use_llm=True)
    rag.add_documents(sample_documents)

    stats = rag.get_stats()
    print(f"✅ 系统初始化完成！")
    print(f"   文档数量: {stats['document_count']}")
    print(f"   存储类型: {stats['storage_type']}")

    questions = [
        "Python是什么？",
        "LangGraph有什么特点？",
        "RAG有什么作用？",
    ]

    for i, question in enumerate(questions, 1):
        print(f"\n{'='*60}")
        print(f"问题 {i}: {question}")
        print("=" * 60)

        answer, docs = rag.query(question)

        print(f"\n📝 回答:\n{answer}")
        print(f"\n📚 检索到 {len(docs)} 个相关文档")

    print("\n" + "=" * 60)
    print("✅ RAG系统演示完成！")
    print("=" * 60)
    print("\n特点:")
    print("  ✓ 使用LLM生成答案")
    print("  ✓ 基于检索上下文回答")
    print("  ✓ 支持多种文档格式")
    print("  ✓ 备用方案保障")
    print("=" * 60)


if __name__ == "__main__":
    main()
