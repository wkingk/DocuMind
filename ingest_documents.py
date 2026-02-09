#!/usr/bin/env python3
"""
文档摄入脚本 - 将data目录下的文档存储到向量数据库

功能:
  - 将 rag_system/data 下的文档存储到向量数据库
  - 记录已存储的文档，避免重复存储
  - 支持增量更新，只存储新增或修改的文档

使用方法:
  python ingest_documents.py

注意事项:
  - 首次执行 cli.py 时不会自动加载文档到向量数据库
  - 如需将文档存入向量数据库，请先执行此脚本
"""

import os
import sys
import json
import hashlib
from pathlib import Path
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from langchain_core.documents import Document
from src.retrieval.vector_store import VectorStoreManager
from src.document_parser import get_parser_factory


class DocumentIngestor:
    """文档摄入管理器 - 管理文档到向量数据库的存储"""

    def __init__(self, data_dir: str = "data", vector_store_dir: str = "./vector_store", tracked_file: str = "ingested_documents.json"):
        """
        初始化文档摄入器

        Args:
            data_dir: 文档目录路径
            vector_store_dir: 向量数据库存储目录
            tracked_file: 已存储文档追踪文件路径
        """
        self.data_dir = Path(data_dir)
        self.vector_store_dir = vector_store_dir or "./vector_store"
        self.tracked_file = Path(tracked_file or "ingested_documents.json")

        self.vector_manager = VectorStoreManager(persist_directory=self.vector_store_dir)
        self.parser_factory = get_parser_factory()

        self.load_tracked_documents()

    def load_tracked_documents(self):
        """加载已存储文档的追踪记录"""
        if self.tracked_file.exists():
            try:
                with open(self.tracked_file, 'r', encoding='utf-8') as f:
                    self.tracked_docs = json.load(f)
            except (json.JSONDecodeError, IOError):
                self.tracked_docs = {}
        else:
            self.tracked_docs = {}

    def save_tracked_documents(self):
        """保存已存储文档的追踪记录"""
        with open(self.tracked_file, 'w', encoding='utf-8') as f:
            json.dump(self.tracked_docs, f, ensure_ascii=False, indent=2)

    def calculate_file_hash(self, file_path: Path) -> str:
        """计算文件的MD5哈希值"""
        hash_md5 = hashlib.md5()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()

    def get_all_document_files(self) -> list:
        """获取data目录下所有支持的文档文件"""
        extensions = self.parser_factory.get_supported_extensions()
        files = []
        for file_path in self.data_dir.rglob('*'):
            if file_path.is_file() and file_path.suffix.lower() in extensions:
                files.append(file_path)
        return files

    def load_document(self, file_path: Path) -> Document:
        """加载单个文档 - 使用解析器工厂"""
        doc = self.parser_factory.parse_document(file_path)

        if doc is None:
            raise ValueError(f"无法解析文档: {file_path}")

        # 更新元数据
        relative_path = str(file_path.relative_to(self.data_dir))
        doc.metadata["source"] = relative_path
        doc.metadata["ingested_at"] = datetime.now().isoformat()

        return doc

    def ingest_documents(self) -> dict:
        """
        将data目录下的文档摄入到向量数据库

        Returns:
            dict: 摄入结果统计
        """
        print("=" * 60)
        print("📚 文档摄入脚本 - 将文档存储到向量数据库")
        print("=" * 60)
        print()

        if not self.data_dir.exists():
            print(f"❌ 目录不存在: {self.data_dir}")
            return {"added": 0, "skipped": 0, "errors": 0}

        print(f"📂 文档目录: {self.data_dir}")
        print(f"💾 向量数据库: {self.vector_store_dir}")
        print(f"📋 追踪文件: {self.tracked_file}")
        print()

        # 显示支持的格式
        extensions = self.parser_factory.get_supported_extensions()
        print("📋 支持的文档格式:")
        ext_list = sorted(extensions)
        for i in range(0, len(ext_list), 5):
            row = ext_list[i:i+5]
            print("  " + "  ".join([f"{ext:8}" for ext in row]))
        print()

        document_files = self.get_all_document_files()
        print(f"📄 发现 {len(document_files)} 个文档文件")
        print()

        added_docs = []
        skipped_docs = []
        error_docs = []

        for file_path in document_files:
            file_hash = self.calculate_file_hash(file_path)
            relative_path = str(file_path.relative_to(self.data_dir))

            print(f"  📄 检查: {relative_path}", end=" ")

            current_hash = self.tracked_docs.get(relative_path, {}).get('hash', '')

            if file_hash == current_hash:
                print("✓ (已存在，跳过)")
                skipped_docs.append(relative_path)
            else:
                try:
                    doc = self.load_document(file_path)
                    self.vector_manager.add_documents([doc])

                    self.tracked_docs[relative_path] = {
                        'hash': file_hash,
                        'ingested_at': datetime.now().isoformat(),
                        'file_name': file_path.name
                    }

                    print("✓ (新增/更新)")
                    added_docs.append(relative_path)
                except Exception as e:
                    print(f"✗ (错误: {e})")
                    error_docs.append(relative_path)

        self.save_tracked_documents()

        print()
        print("=" * 60)
        print("📊 摄入结果统计")
        print("=" * 60)
        print(f"  ✅ 新增/更新: {len(added_docs)} 个文档")
        print(f"  ⏭️  跳过(未修改): {len(skipped_docs)} 个文档")
        print(f"  ❌ 错误: {len(error_docs)} 个文档")
        print()

        if added_docs:
            print("新增/更新的文档:")
            for doc in added_docs:
                print(f"    - {doc}")
            print()

        if skipped_docs:
            print("跳过的文档:")
            for doc in skipped_docs:
                print(f"    - {doc}")
            print()

        if error_docs:
            print("错误的文档:")
            for doc in error_docs:
                print(f"    - {doc}")
            print()

        return {
            "added": len(added_docs),
            "skipped": len(skipped_docs),
            "errors": len(error_docs),
            "added_docs": added_docs,
            "skipped_docs": skipped_docs,
            "error_docs": error_docs
        }

    def clear_vector_store(self) -> bool:
        """
        清空向量数据库并重置追踪记录

        Returns:
            bool: 是否成功
        """
        try:
            self.vector_manager.clear()
            self.tracked_docs = {}
            self.save_tracked_documents()
            print("✅ 已清空向量数据库和追踪记录")
            return True
        except Exception as e:
            print(f"❌ 清空失败: {e}")
            return False

    def show_status(self):
        """显示当前状态"""
        print()
        print("=" * 60)
        print("📊 当前状态")
        print("=" * 60)
        print(f"  📂 文档目录: {self.data_dir}")
        print(f"  💾 向量数据库: {self.vector_store_dir}")
        print(f"  📋 追踪文件: {self.tracked_file}")
        print()

        document_files = self.get_all_document_files()
        tracked_count = len(self.tracked_docs)
        current_count = len(document_files)

        print(f"  📄 发现文档数: {current_count}")
        print(f"  📚 已摄入文档数: {tracked_count}")
        print()

        if current_count > tracked_count:
            diff = current_count - tracked_count
            print(f"  ⚠️  有 {diff} 个文档尚未摄入")
        elif current_count < tracked_count:
            diff = tracked_count - current_count
            print(f"  ⚠️  有 {diff} 个文档已被删除或移动")
        else:
            print("  ✅ 所有文档都已摄入")

        stats = self.vector_manager.get_stats()
        print()
        print(f"  💾 向量存储类型: {stats.get('storage_type', '未知')}")
        print(f"  📏 文档向量数量: {stats.get('document_count', 0)}")
        print()


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(
        description="文档摄入脚本 - 将data目录下的文档存储到向量数据库"
    )
    parser.add_argument(
        '--data-dir', '-d',
        default='data',
        help='文档目录路径 (默认: data)'
    )
    parser.add_argument(
        '--vector-store', '-v',
        default='./vector_store',
        help='向量数据库存储目录 (默认: ./vector_store)'
    )
    parser.add_argument(
        '--tracked-file', '-t',
        default='ingested_documents.json',
        help='已存储文档追踪文件 (默认: ingested_documents.json)'
    )
    parser.add_argument(
        '--status', '-s',
        action='store_true',
        help='显示当前状态'
    )
    parser.add_argument(
        '--clear', '-c',
        action='store_true',
        help='清空向量数据库和追踪记录'
    )

    args = parser.parse_args()

    if args.clear:
        ingestor = DocumentIngestor(
            data_dir=args.data_dir,
            vector_store_dir=args.vector_store,
            tracked_file=args.tracked_file
        )
        confirm = input("⚠️  确定要清空所有数据吗? (输入 'yes' 确认): ")
        if confirm.lower() == 'yes':
            ingestor.clear_vector_store()
        else:
            print("已取消")
        return

    if args.status:
        ingestor = DocumentIngestor(
            data_dir=args.data_dir,
            vector_store_dir=args.vector_store,
            tracked_file=args.tracked_file
        )
        ingestor.show_status()
        return

    ingestor = DocumentIngestor(
        data_dir=args.data_dir,
        vector_store_dir=args.vector_store,
        tracked_file=args.tracked_file
    )
    result = ingestor.ingest_documents()

    if result['errors'] > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
