#!/usr/bin/env python3
"""
FTP服务器启动脚本 - 为RAG系统提供远程文件上传服务

功能:
  - 启动FTP服务器，支持匿名访问
  - 上传的文件自动解析并加入向量数据库
  - 支持PDF、DOCX、XLSX、TXT、MD等多种格式

使用方法:
  python start_ftp_server.py
  python start_ftp_server.py --port 2121
  python start_ftp_server.py --upload-dir ./my_uploads

参数:
  --host: 监听地址 (默认: 0.0.0.0)
  --port: 监听端口 (默认: 2121)
  --upload-dir: 上传文件保存目录 (默认: ./ftp_uploads)
  --vector-store: 向量数据库存储目录 (默认: ./vector_store)
  --no-process-existing: 启动时不处理已存在的文件

FTP连接示例:
  ftp localhost 2121
  用户名: anonymous
  密码: (任意邮箱地址)
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.ftp_server import start_ftp_server

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="RAG系统FTP服务器 - 远程文档上传服务",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 使用默认设置启动
  python start_ftp_server.py

  # 指定端口和上传目录
  python start_ftp_server.py --port 2122 --upload-dir ./uploads

  # 不处理已存在的文件
  python start_ftp_server.py --no-process-existing

FTP客户端连接:
  ftp localhost 2121
  用户名: anonymous
  密码: your@email.com
        """
    )

    parser.add_argument(
        "--host",
        default="0.0.0.0",
        help="监听地址 (默认: 0.0.0.0)"
    )
    parser.add_argument(
        "--port", "-p",
        type=int,
        default=2121,
        help="监听端口 (默认: 2121)"
    )
    parser.add_argument(
        "--upload-dir", "-u",
        default="./ftp_uploads",
        help="上传文件保存目录 (默认: ./ftp_uploads)"
    )
    parser.add_argument(
        "--vector-store", "-v",
        default="./vector_store",
        help="向量数据库存储目录 (默认: ./vector_store)"
    )
    parser.add_argument(
        "--no-process-existing",
        action="store_true",
        help="启动时不处理已存在的文件"
    )

    args = parser.parse_args()

    start_ftp_server(
        host=args.host,
        port=args.port,
        upload_dir=args.upload_dir,
        vector_store_dir=args.vector_store,
        process_existing=not args.no_process_existing
    )
