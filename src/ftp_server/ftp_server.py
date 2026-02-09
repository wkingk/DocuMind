"""FTP服务器模块 - 支持匿名访问和自动文档处理"""
import os
import sys
import threading
import time
from pathlib import Path
from datetime import datetime
from typing import Callable, Optional

try:
    from pyftpdlib.authorizers import DummyAuthorizer
    from pyftpdlib.handlers import FTPHandler
    from pyftpdlib.servers import FTPServer
except ImportError:
    print("Warning: pyftpdlib not installed. FTP server will not be available.")
    DummyAuthorizer = None
    FTPHandler = None
    FTPServer = None

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class DocumentProcessor:
    """文档处理器 - 处理上传的文件并添加到向量数据库"""

    def __init__(
        self,
        upload_dir: str,
        vector_store_dir: str = "./vector_store",
        processed_dir: str = None
    ):
        """
        初始化文档处理器

        Args:
            upload_dir: 上传文件目录
            vector_store_dir: 向量数据库存储目录
            processed_dir: 处理完成后文件移动到的目录
        """
        self.upload_dir = Path(upload_dir)
        self.vector_store_dir = vector_store_dir
        self.processed_dir = Path(processed_dir) if processed_dir else self.upload_dir / "processed"
        self.processed_dir.mkdir(parents=True, exist_ok=True)

        self._init_vector_store()

    def _init_vector_store(self):
        """初始化向量存储管理器"""
        try:
            from src.retrieval.vector_store import VectorStoreManager
            self.vector_manager = VectorStoreManager(self.vector_store_dir)
        except ImportError as e:
            print(f"Warning: Could not import VectorStoreManager: {e}")
            self.vector_manager = None

    def process_file(self, file_path: Path) -> bool:
        """
        处理单个文件

        Args:
            file_path: 文件路径

        Returns:
            bool: 是否成功处理
        """
        try:
            print(f"\n📄 处理文件: {file_path.name}")

            # 导入文档解析器
            from src.document_parser import parse_document

            # 解析文档
            doc = parse_document(file_path)

            if doc is None:
                print(f"  ❌ 无法解析文件: {file_path.name}")
                return False

            # 添加到向量数据库
            if self.vector_manager:
                doc.metadata["uploaded_at"] = datetime.now().isoformat()
                doc.metadata["upload_source"] = "ftp"

                self.vector_manager.add_documents([doc])
                print(f"  ✅ 已添加到向量数据库")

                # 移动文件到已处理目录
                processed_file = self.processed_dir / file_path.name
                counter = 1
                while processed_file.exists():
                    stem = file_path.stem
                    suffix = file_path.suffix
                    processed_file = self.processed_dir / f"{stem}_{counter}{suffix}"
                    counter += 1

                file_path.rename(processed_file)
                print(f"  📁 已移动到: {processed_file}")

                return True
            else:
                print(f"  ⚠️  向量存储管理器未初始化")
                return False

        except Exception as e:
            print(f"  ❌ 处理文件时出错: {e}")
            import traceback
            traceback.print_exc()
            return False

    def process_pending_files(self):
        """处理所有待处理的文件"""
        if not self.upload_dir.exists():
            return

        from src.document_parser import get_parser_factory
        factory = get_parser_factory()
        supported_extensions = factory.get_supported_extensions()

        files_processed = 0
        files_failed = 0

        for file_path in self.upload_dir.iterdir():
            if file_path.is_file() and file_path.suffix.lower() in supported_extensions:
                if self.process_file(file_path):
                    files_processed += 1
                else:
                    files_failed += 1

        if files_processed > 0 or files_failed > 0:
            print(f"\n📊 批量处理完成: 成功 {files_processed}, 失败 {files_failed}")


class FTPDocumentHandler(FTPHandler if FTPHandler else object):
    """自定义FTP处理器 - 上传完成后自动处理文档"""

    document_processor: Optional[DocumentProcessor] = None

    def on_file_received(self, file):
        """文件接收完成时的回调"""
        super().on_file_received(file)

        file_path = Path(file)
        print(f"\n📥 FTP上传完成: {file_path.name}")

        # 检查文件扩展名
        from src.document_parser import get_parser_factory
        factory = get_parser_factory()

        if file_path.suffix.lower() in factory.get_supported_extensions():
            if self.document_processor:
                # 延迟处理，等待文件完全写入
                time.sleep(0.5)
                self.document_processor.process_file(file_path)
        else:
            print(f"  ⚠️  不支持的文件类型: {file_path.suffix}")


class FTPServerManager:
    """FTP服务器管理器"""

    def __init__(
        self,
        host: str = "0.0.0.0",
        port: int = 2121,
        upload_dir: str = "./ftp_uploads",
        vector_store_dir: str = "./vector_store",
        anonymous_only: bool = True
    ):
        """
        初始化FTP服务器

        Args:
            host: 监听地址
            port: 监听端口
            upload_dir: 上传文件保存目录
            vector_store_dir: 向量数据库存储目录
            anonymous_only: 是否只允许匿名访问
        """
        if FTPServer is None:
            raise ImportError("pyftpdlib is required. Install with: pip install pyftpdlib")

        self.host = host
        self.port = port
        self.upload_dir = Path(upload_dir)
        self.upload_dir.mkdir(parents=True, exist_ok=True)

        # 创建子目录
        (self.upload_dir / "documents").mkdir(exist_ok=True)
        (self.upload_dir / "processed").mkdir(exist_ok=True)

        self.vector_store_dir = vector_store_dir
        self.anonymous_only = anonymous_only
        self.server: Optional[FTPServer] = None

        # 初始化文档处理器
        self.document_processor = DocumentProcessor(
            upload_dir=self.upload_dir / "documents",
            vector_store_dir=self.vector_store_dir,
            processed_dir=self.upload_dir / "processed"
        )

        # 设置FTP处理器
        FTPDocumentHandler.document_processor = self.document_processor

        self._setup_server()

    def _setup_server(self):
        """配置FTP服务器"""
        # 创建授权器
        authorizer = DummyAuthorizer()

        # 添加匿名用户权限
        permissions = "elradfmw"  # 列出、进入目录、读取、追加、删除、创建目录、重命名、写入
        authorizer.add_anonymous(str(self.upload_dir / "documents"), perm=permissions)

        # 创建FTP处理器
        handler = FTPDocumentHandler
        handler.authorizer = authorizer
        handler.banner = "Welcome to RAG System FTP Server"
        handler.passive_ports = range(60000, 65535)

        # 创建服务器
        self.server = FTPServer((self.host, self.port), handler)
        self.server.max_cons = 256
        self.server.max_cons_per_ip = 5

    def start(self, blocking: bool = True):
        """
        启动FTP服务器

        Args:
            blocking: 是否阻塞当前线程
        """
        print("=" * 60)
        print("🚀 RAG系统FTP服务器")
        print("=" * 60)
        print(f"📡 监听地址: {self.host}:{self.port}")
        print(f"📁 上传目录: {self.upload_dir / 'documents'}")
        print(f"💾 向量数据库: {self.vector_store_dir}")
        print(f"👤 访问方式: 匿名访问")
        print()
        print("支持的文件格式:")

        from src.document_parser import get_parser_factory
        factory = get_parser_factory()
        for ext in sorted(factory.get_supported_extensions()):
            print(f"  • {ext}")

        print()
        print("使用说明:")
        print(f"  ftp {self.host} {self.port}")
        print("  用户名: anonymous")
        print("  密码: (任意邮箱)")
        print()
        print("按 Ctrl+C 停止服务器")
        print("=" * 60)
        print()

        if blocking:
            try:
                self.server.serve_forever()
            except KeyboardInterrupt:
                print("\n\n🛑 正在停止FTP服务器...")
                self.stop()
        else:
            threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def stop(self):
        """停止FTP服务器"""
        if self.server:
            self.server.close_all()
            print("✅ FTP服务器已停止")

    def process_existing_files(self):
        """处理已存在的文件（启动时调用）"""
        print("\n📂 检查并处理已存在的文件...")
        self.document_processor.process_pending_files()


def start_ftp_server(
    host: str = "0.0.0.0",
    port: int = 2121,
    upload_dir: str = "./ftp_uploads",
    vector_store_dir: str = "./vector_store",
    process_existing: bool = True
):
    """
    便捷函数：启动FTP服务器

    Args:
        host: 监听地址
        port: 监听端口
        upload_dir: 上传目录
        vector_store_dir: 向量数据库存储目录
        process_existing: 是否处理已存在的文件
    """
    server = FTPServerManager(
        host=host,
        port=port,
        upload_dir=upload_dir,
        vector_store_dir=vector_store_dir
    )

    if process_existing:
        server.process_existing_files()

    server.start(blocking=True)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="RAG系统FTP服务器")
    parser.add_argument("--host", default="0.0.0.0", help="监听地址 (默认: 0.0.0.0)")
    parser.add_argument("--port", "-p", type=int, default=2121, help="监听端口 (默认: 2121)")
    parser.add_argument("--upload-dir", "-u", default="./ftp_uploads", help="上传目录")
    parser.add_argument("--vector-store", "-v", default="./vector_store", help="向量数据库目录")
    parser.add_argument("--no-process-existing", action="store_true", help="不处理已存在的文件")

    args = parser.parse_args()

    start_ftp_server(
        host=args.host,
        port=args.port,
        upload_dir=args.upload_dir,
        vector_store_dir=args.vector_store,
        process_existing=not args.no_process_existing
    )
