# DocuMind

An intelligent document Q&A system based on LangGraph and LLM. Supports multiple document formats, FTP remote upload, and provides smart document understanding and question answering capabilities.

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## ✨ Features

- **📄 Multi-Format Support**: PDF, Word (DOCX), Excel (XLSX/XLS), Markdown, TXT, CSV, and more
- **🌐 FTP Remote Upload**: Upload documents via FTP, automatically parsed and indexed
- **🧠 Intelligent Q&A**: Powered by LLM (Alibaba Tongyi Qwen, OpenAI, Zhipu AI) for natural language understanding
- **💾 Vector Database**: Persistent storage with incremental updates
- **🔍 Smart Retrieval**: Context-aware document retrieval and answer generation
- **⚡ Multiple LLM Support**: Compatible with Tongyi Qwen, OpenAI GPT, Zhipu GLM, and HuggingFace models
- **🔄 Modular Architecture**: Easy to extend and customize

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- Git

### Installation

1. **Clone the repository**

```bash
git clone https://github.com/yourusername/documind.git
cd documind/rag_system
```

2. **Create virtual environment**

```bash
python3 -m venv myenv
source myenv/bin/activate  # Linux/Mac
# or: myenv\Scripts\activate  # Windows
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Configure environment variables**

Copy the example environment file and configure your API keys:

```bash
cp .env.example .env
```

Edit `.env` with your preferred LLM provider:

```bash
# Option 1: Alibaba Tongyi Qwen (Recommended for Chinese)
DASHSCOPE_API_KEY=your-dashscope-api-key
TONGYI_MODEL=qwen-long-latest

# Option 2: OpenAI
OPENAI_API_KEY=sk-your-openai-key

# Option 3: Zhipu AI
ZHIPUAI_API_KEY=your-zhipu-api-key
```

### Usage

#### Method 1: Local Document Ingestion

Place documents in the `data/` directory:

```bash
cp /path/to/your/document.pdf data/
cp /path/to/your/report.docx data/
```

Ingest documents:

```bash
python ingest_documents.py
```

#### Method 2: FTP Remote Upload

Start the FTP server:

```bash
python start_ftp_server.py
# or with custom port: python start_ftp_server.py --port 2122
```

Connect via FTP client:

```bash
ftp localhost 2121
# Username: anonymous
# Password: any email address
```

Upload files via FTP, they will be automatically parsed and indexed.

#### Interactive Q&A

Start the CLI:

```bash
python cli.py
```

Example queries:

```
🤖 DocuMind - Intelligent Document Assistant
============================================

❓ What is the vacation period for Wang Kai?
📝 Wang Kai's vacation period is from August 11, 2025 to August 15, 2025.

❓ Who is the manager of Wang Kai?
📝 Wang Kai's manager is Luke.
```

## 📁 Project Structure

```
documind/
├── rag_system/
│   ├── cli.py                    # Interactive CLI
│   ├── ingest_documents.py       # Document ingestion
│   ├── start_ftp_server.py       # FTP server launcher
│   ├── keyword_rag.py            # RAG system core
│   ├── data/                     # Local documents directory
│   ├── ftp_uploads/              # FTP upload directory
│   │   ├── documents/           # Pending processing
│   │   └── processed/           # Processed files
│   ├── src/
│   │   ├── document_parser/     # Document parsers
│   │   │   ├── pdf_parser.py
│   │   │   ├── word_parser.py
│   │   │   ├── excel_parser.py
│   │   │   └── text_parser.py
│   │   ├── ftp_server/          # FTP server module
│   │   ├── generation/          # LLM generation
│   │   ├── retrieval/           # Vector store & retrieval
│   │   └── config.py            # Configuration
│   ├── vector_store/            # Vector database storage
│   ├── requirements.txt
│   └── .env.example             # Environment variables template
└── README.md
```

## 🔧 Configuration

### Supported LLM Providers

The system automatically selects LLM in the following priority:

1. **Alibaba Tongyi Qwen** (Chinese optimized)
   - Model: `qwen-long-latest`
   - Get API key: https://dashscope.aliyun.com/

2. **OpenAI GPT**
   - Model: `gpt-3.5-turbo`
   - Get API key: https://platform.openai.com/

3. **Zhipu AI GLM**
   - Model: `glm-4`
   - Get API key: https://open.bigmodel.cn/

4. **HuggingFace** (Free, slow)
   - Model: `Qwen/Qwen2.5-0.5B-Instruct`
   - No API key required

### FTP Server Configuration

Default FTP settings:
- Host: `0.0.0.0`
- Port: `2121`
- Anonymous access enabled
- Upload directory: `./ftp_uploads/documents`

Custom configuration:

```bash
python start_ftp_server.py --host 0.0.0.0 --port 2122 --upload-dir ./custom_uploads
```

## 📝 Supported Document Formats

| Format | Extensions | Description |
|--------|-----------|-------------|
| PDF | `.pdf` | Portable Document Format |
| Word | `.docx` | Microsoft Word documents |
| Excel | `.xlsx`, `.xls` | Spreadsheets |
| Markdown | `.md`, `.markdown` | Markdown files |
| Text | `.txt`, `.rst` | Plain text files |
| CSV | `.csv` | Comma-separated values |

## 🛠️ Development

### Running Tests

```bash
pytest tests/ -v
```

### Project Architecture

```
User Query → Document Retrieval → LLM Generation → Answer
     ↑              ↑                  ↑
     └──────── Vector Store ──────────┘
```

**Workflow:**
1. **Document Ingestion**: Parse documents → Extract text → Store in vector database
2. **Query Processing**: User question → Retrieve relevant documents → Generate answer
3. **FTP Upload**: Remote file upload → Auto-parse → Incremental indexing

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [LangChain](https://github.com/langchain-ai/langchain) - LLM application framework
- [LangGraph](https://github.com/langchain-ai/langgraph) - Stateful, multi-agent workflows
- [ChromaDB](https://github.com/chroma-core/chroma) - Vector database
- [PyMuPDF](https://github.com/pymupdf/PyMuPDF) - PDF parsing

## 📧 Contact

For questions or feedback, please open an issue on GitHub.

---

**Note**: This project is for educational and research purposes. Please ensure compliance with relevant laws and regulations when using LLM APIs.
