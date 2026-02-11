#!/usr/bin/env python3
"""
RAG System Interactive CLI

Supported Commands:
  /help        - Show help information
  /reload      - Reload documents
  /exit        - Exit program
  /status      - Show current status
  /stats       - Show document statistics

Type your question directly to query
"""

import os
import sys
import time
from pathlib import Path

# Add project path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from keyword_rag import KeywordRAGSystem
from src.retrieval.vector_store import VectorStoreManager
from src.config import VECTOR_STORE_PATH


class RAGCLI:
    """RAG System Interactive CLI"""

    def __init__(self):
        self.rag = KeywordRAGSystem()
        self.document_count = 0
        self.query_count = 0
        self.start_time = time.time()
        self.vector_manager = VectorStoreManager(persist_directory=VECTOR_STORE_PATH)

    def load_from_vector_store(self) -> int:
        """Load documents from vector store"""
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
                print(f"  ✓ Loaded {len(docs)} documents from vector store")
            else:
                print("  ⚠️  Vector store is empty")
                self.document_count = 0
            return self.document_count
        except Exception as e:
            print(f"  ✗ Failed to load from vector store: {e}")
            return 0

    def print_banner(self):
        """Print welcome banner"""
        print("\n" + "=" * 60)
        print("  🤖 DocuMind - Intelligent Document Assistant")
        print("=" * 60)
        print()

    def print_status(self):
        """Print current status"""
        uptime = int(time.time() - self.start_time)
        minutes, seconds = divmod(uptime, 60)

        print("\n" + "-" * 40)
        print("📊 Current Status:")
        print(f"  • Documents loaded: {self.document_count}")
        print(f"  • Questions answered: {self.query_count}")
        print(f"  • Uptime: {minutes}m {seconds}s")
        print("-" * 40)

    def print_help(self):
        """Print help information"""
        print("\n" + "=" * 50)
        print("📖 Help Information")
        print("=" * 50)
        print("""
Commands:
  /help, /h      - Show this help message
  /reload, /r    - Reload documents
  /status, /s    - Show current status
  /stats         - Show document statistics
  /clear, /c     - Clear screen
  /exit, /quit   - Exit program

Usage:
  Type your question and press Enter
  System will retrieve relevant documents and generate answer

Tips:
   • Upload documents via FTP to the system
   • More specific questions yield better answers
   • Press Ctrl+C to interrupt at any time
""")

    def process_query(self, query: str) -> bool:
        """Process user query"""
        if not query.strip():
            return True

        # Count query
        self.query_count += 1

        print("\n" + "-" * 50)
        print("🔍 Retrieving...")
        print("-" * 50)

        try:
            answer, docs = self.rag.query(query)

            print(f"\n📝 Answer:\n{answer}")
            print(f"\n📚 Reference Documents ({len(docs)}):")

            for i, doc in enumerate(docs, 1):
                source = doc.metadata.get('source', 'Unknown source')
                print(f"  {i}. {source}")

        except Exception as e:
            print(f"\n❌ Error: {e}")

        return True

    def run(self):
        """Run interactive terminal"""
        self.print_banner()

        # Load documents
        print("📂 Loading documents...")

        count = self.load_from_vector_store()
        if count == 0:
            print("\n⚠️  Vector store is empty!")
            print("📁 Please upload documents via FTP")
            print("Example:")
            print("  python start_ftp_server.py  # Start FTP server")
        else:
            print(f"\n✅ Successfully loaded {count} documents")

        print("\n" + "=" * 50)
        print("💡 Type /help for help")
        print("=" * 50)

        try:
            while True:
                try:
                    # Show prompt
                    query = input("\n❓ ").strip()

                    # Process commands
                    if query.startswith('/'):
                        cmd = query.lower().split()[0]

                        if cmd in ['/exit', '/quit', '/q']:
                            print("\n👋 Goodbye! Thanks for using DocuMind")
                            break

                        elif cmd in ['/help', '/h']:
                            self.print_help()

                        elif cmd in ['/reload', '/r']:
                            print("\n🔄 Reloading documents...")
                            count = self.load_from_vector_store()
                            if count > 0:
                                print(f"\n✅ Successfully loaded {count} documents")
                            else:
                                print("\n⚠️  Vector store is empty")

                        elif cmd in ['/status', '/s']:
                            self.print_status()

                        elif cmd in ['/stats']:
                            if self.rag:
                                print(f"\n📊 Document Statistics:")
                                print(f"  • Total documents: {self.document_count}")
                                print(f"  • Total questions: {self.query_count}")
                            else:
                                print("\n⚠️  No documents loaded")

                        elif cmd in ['/clear', '/c']:
                            os.system('cls' if os.name == 'nt' else 'clear')
                            self.print_banner()

                        else:
                            print(f"\n❓ Unknown command: {cmd}")
                            print("   Type /help for help")

                    else:
                        self.process_query(query)

                except KeyboardInterrupt:
                    print("\n\n👋 Interrupt signal detected, exiting...")
                    break
                except EOFError:
                    print("\n\n👋 EOF detected, exiting...")
                    break

        except Exception as e:
            print(f"\n❌ Program error: {e}")
            raise


def main():
    """Main function"""
    from src.config import VECTOR_STORE_PATH

    if not Path(VECTOR_STORE_PATH).exists():
        print(f"❌ Vector store does not exist: {VECTOR_STORE_PATH}")
        print("Please upload documents via FTP first")
        print("Example:")
        print("  python start_ftp_server.py  # Start FTP server to upload documents")
        sys.exit(1)

    cli = RAGCLI()
    cli.run()


if __name__ == "__main__":
    main()
