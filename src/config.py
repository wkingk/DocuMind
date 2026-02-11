"""RAG System Configuration Management"""
import os
from dotenv import load_dotenv

load_dotenv()

# Zhipu AI GLM Configuration (Optional)
ZHIPUAI_API_KEY = os.getenv("ZHIPUAI_API_KEY")
GLM_MODEL = os.getenv("GLM_MODEL", "glm-4")

# HuggingFace Free Inference API Configuration (Default, no API Key required)
HF_MODEL = os.getenv("HF_MODEL", "Qwen/Qwen2.5-0.5B-Instruct")
HF_API_URL = f"https://api-inference.huggingface.co/models/{HF_MODEL}"

VECTOR_STORE_PATH = os.getenv("VECTOR_STORE_PATH", "./vector_store")
