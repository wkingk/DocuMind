"""RAG系统的配置管理"""
import os
from dotenv import load_dotenv

load_dotenv()

# 智谱AI GLM配置（可选）
ZHIPUAI_API_KEY = os.getenv("ZHIPUAI_API_KEY")
GLM_MODEL = os.getenv("GLM_MODEL", "glm-4")

# HuggingFace免费推理API配置（默认使用，无需API Key）
HF_MODEL = os.getenv("HF_MODEL", "Qwen/Qwen2.5-0.5B-Instruct")
HF_API_URL = f"https://api-inference.huggingface.co/models/{HF_MODEL}"

VECTOR_STORE_PATH = os.getenv("VECTOR_STORE_PATH", "./vector_store")
