#!/usr/bin/env python3
"""
RAG系统交互式终端界面

支持命令:
  /help        - 显示帮助信息
  /reload      - 重新加载文档
  /exit        - 退出程序
  /status      - 显示当前状态
  /stats       - 显示文档统计

直接输入问题即可查询
"""

import os
import sys
import time
from pathlib import Path

# 添加项目路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from langchain_core.documents import Document
from keyword_rag import KeywordRAGSystem
from src.retrieval.vector_store import VectorStoreManager
from src.config import VECTOR_STORE_PATH
from src.document_parser import get_parser_factory


class RAGCLI:
    """RAG系统交互式终端"""

    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.rag = KeywordRAGSystem()
        self.document_count = 0
        self.query_count = 0
        self.start_time = time.time()
        self.vector_manager = VectorStoreManager(persist_directory=VECTOR_STORE_PATH)
        self.parser_factory = get_parser_factory()

    def load_documents(self) -> int:
        """从data目录加载文档 - 支持多种格式"""
        documents = []

        if not self.data_dir.exists():
            print(f"⚠️  目录不存在: {self.data_dir}")
            return 0

        # 获取所有支持的文件格式
        extensions = self.parser_factory.get_supported_extensions()

        for file_path in self.data_dir.rglob('*'):
            if file_path.is_file() and file_path.suffix.lower() in extensions:
                try:
                    # 使用文档解析器加载
                    doc = self.parser_factory.parse_document(file_path)
                    if doc:
                        # 更新元数据
                        doc.metadata["source"] = str(file_path.relative_to(self.data_dir))
                        documents.append(doc)
                        print(f"  ✓ 加载: {file_path.name}")
                except Exception as e:
                    print(f"  ✗ 错误: {file_path.name} - {e}")

        # 初始化RAG系统
        self.rag = KeywordRAGSystem()
        self.rag.add_documents(documents)
        self.document_count = len(documents)

        return len(documents)

    def load_from_vector_store(self) -> int:
        """从向量数据库加载文档"""
        if not self.vector_manager:
            return 0

        try:
            self.vector_manager.create_store()
            store = self.vector_manager.get_store()
            if hasattr(store, 'documents'):
                docs = store.documents
            else:
                docs = []
            if docs:
                self.rag = KeywordRAGSystem()
                self.rag.add_documents(docs)
                self.document_count = len(docs)
                print(f"  ✓ 从向量数据库加载: {len(docs)} 篇文档")
            else:
                print("  ⚠️  向量数据库为空")
                self.document_count = 0
            return self.document_count
        except Exception as e:
            print(f"  ✗ 从向量数据库加载失败: {e}")
            return 0

    def print_banner(self):
        """打印欢迎界面"""
        print("\n" + "=" * 60)
        print("  🤖 RAG智能助手 - 交互式终端")
        print("=" * 60)
        print()

    def print_status(self):
        """打印当前状态"""
        uptime = int(time.time() - self.start_time)
        minutes, seconds = divmod(uptime, 60)

        print("\n" + "-" * 40)
        print("📊 当前状态:")
        print(f"  • 已加载文档: {self.document_count} 篇")
        print(f"  • 已回答问题: {self.query_count} 个")
        print(f"  • 运行时间: {minutes}分{seconds}秒")
        print("-" * 40)

    def print_help(self):
        """打印帮助信息"""
        print("\n" + "=" * 50)
        print("📖 帮助信息")
        print("=" * 50)
        print("""
命令:
  /help, /h      - 显示此帮助信息
  /reload, /r     - 重新加载文档
  /status, /s     - 显示当前状态
  /stats          - 显示文档统计
  /clear, /c      - 清屏
  /exit, /quit    - 退出程序

使用:
  直接输入问题，按回车发送
  系统会检索相关文档并生成回答

提示:
  • 可以问关于data目录下文档的问题
  • 问题越具体，回答越准确
  • 使用Ctrl+C可随时中断
""")

    def process_query(self, query: str) -> bool:
        """处理用户查询"""
        if not query.strip():
            return True

        # 统计查询次数
        self.query_count += 1

        print("\n" + "-" * 50)
        print("🔍 检索中...")
        print("-" * 50)

        try:
            answer, docs = self.rag.query(query)

            print(f"\n📝 回答:\n{answer}")
            print(f"\n📚 参考文档 ({len(docs)} 篇):")

            for i, doc in enumerate(docs, 1):
                source = doc.metadata.get('source', '未知来源')
                print(f"  {i}. {source}")

        except Exception as e:
            print(f"\n❌ 错误: {e}")

        return True

    def run(self):
        """运行交互式终端"""
        self.print_banner()

        # 加载文档
        print("📂 正在加载文档...")

        count = self.load_from_vector_store()
        if count == 0:
            print("\n⚠️  向量数据库为空!")
            print("📁 请先执行 ingest_documents.py 脚本将文档存入向量数据库")
            print("示例:")
            print("  python ingest_documents.py")
        else:
            print(f"\n✅ 成功加载 {count} 篇文档")

        print("\n" + "=" * 50)
        print("💡 输入 /help 查看帮助")
        print("=" * 50)

        try:
            while True:
                try:
                    # 显示提示符
                    query = input("\n❓ ").strip()

                    # 处理命令
                    if query.startswith('/'):
                        cmd = query.lower().split()[0]

                        if cmd in ['/exit', '/quit', '/q']:
                            print("\n👋 再见！感谢使用RAG智能助手")
                            break

                        elif cmd in ['/help', '/h']:
                            self.print_help()

                        elif cmd in ['/reload', '/r']:
                            print("\n🔄 重新加载文档...")
                            count = self.load_from_vector_store()
                            if count > 0:
                                print(f"\n✅ 成功加载 {count} 篇文档")
                            else:
                                print("\n⚠️  向量数据库为空，请先执行 ingest_documents.py")

                        elif cmd in ['/status', '/s']:
                            self.print_status()

                        elif cmd in ['/stats']:
                            if self.rag:
                                print(f"\n📊 文档统计:")
                                print(f"  • 总文档数: {self.document_count}")
                                print(f"  • 总问题数: {self.query_count}")
                            else:
                                print("\n⚠️  尚未加载文档")

                        elif cmd in ['/clear', '/c']:
                            os.system('cls' if os.name == 'nt' else 'clear')
                            self.print_banner()

                        else:
                            print(f"\n❓ 未知命令: {cmd}")
                            print("   输入 /help 查看帮助")

                    else:
                        self.process_query(query)

                except KeyboardInterrupt:
                    print("\n\n👋 检测到中断信号，正在退出...")
                    break
                except EOFError:
                    print("\n\n👋 检测到EOF，正在退出...")
                    break

        except Exception as e:
            print(f"\n❌ 程序错误: {e}")
            raise


def main():
    """主函数"""
    from src.config import VECTOR_STORE_PATH
    import argparse

    parser = argparse.ArgumentParser(description="RAG系统交互式终端")
    parser.add_argument(
        '--data-dir', '-d',
        default='data',
        help='文档目录路径 (默认: data)'
    )

    args = parser.parse_args()

    data_dir = args.data_dir

    if not Path(VECTOR_STORE_PATH).exists():
        print(f"❌ 向量数据库不存在: {VECTOR_STORE_PATH}")
        print("请先执行 ingest_documents.py 脚本将文档存入向量数据库")
        print("示例:")
        print("  python ingest_documents.py")
        sys.exit(1)

    cli = RAGCLI(data_dir=data_dir)
    cli.run()


if __name__ == "__main__":
    main()
