"""智能生成器 - 使用大模型理解自然语言并生成答案"""
from typing import TypedDict, Optional
from langchain_core.documents import Document
from dotenv import load_dotenv
import os

# 加载环境变量
load_dotenv()


class GenerationState(TypedDict):
    """生成节点的状态定义"""
    question: str
    context: str
    documents: list[Document]
    answer: str


# 改进的系统提示，让模型更好地理解问题并从文档中提取答案
SYSTEM_PROMPT = """你是一个智能文档问答助手。你的任务是根据提供的文档内容回答用户的问题。

## 回答要求：
1. 仔细阅读文档内容，找到与问题相关的信息
2. 用简洁的自然语言回答，不要只是复制原文
3. 如果文档中有明确答案，直接回答
4. 如果信息不完整，说明你还知道什么
5. 如果完全找不到答案，诚实地说"根据现有文档，我找不到相关信息"

## 文档内容：
{context}

## 用户问题：
{question}

请用中文回答，保持简洁明了。"""


class SmartGenerator:
    """智能生成器 - 使用LLM理解文档并生成答案"""

    def __init__(self, temperature: float = 0):
        self.temperature = temperature
        self.llm = None
        self.model_name = "Unknown"
        self._init_llm()

    def _init_llm(self):
        """初始化LLM，按优先级尝试：阿里云(通义千问) -> OpenAI -> 智谱AI -> HuggingFace"""
        
        # 1. 尝试阿里云通义千问
        dashscope_key = os.getenv("DASHSCOPE_API_KEY")
        if dashscope_key:
            try:
                from langchain_community.chat_models import ChatTongyi
                # 使用用户指定的模型 qwen-long-latest
                model = os.getenv("TONGYI_MODEL", "qwen-long-latest")
                os.environ["DASHSCOPE_API_KEY"] = dashscope_key
                self.llm = ChatTongyi(model=model)
                self.model_name = model
                print(f"✅ 使用阿里云通义千问模型: {model}")
                return
            except Exception as e:
                print(f"⚠️  阿里云通义千问初始化失败: {e}")

        # 2. 尝试OpenAI
        openai_key = os.getenv("OPENAI_API_KEY")
        if openai_key:
            try:
                from langchain_openai import ChatOpenAI
                self.llm = ChatOpenAI(
                    model="gpt-3.5-turbo",
                    temperature=self.temperature
                )
                self.model_name = "gpt-3.5-turbo"
                print("✅ 使用 OpenAI GPT-3.5 模型")
                return
            except Exception as e:
                print(f"⚠️  OpenAI 初始化失败: {e}")

        # 3. 尝试智谱AI (暂时禁用，因为有超时问题)
        # zhipu_key = os.getenv("ZHIPUAI_API_KEY")
        # if zhipu_key:
        #     try:
        #         from langchain_community.chat_models import ChatZhipuAI
        #         os.environ["ZHIPUAI_API_KEY"] = zhipu_key
        #         self.llm = ChatZhipuAI(
        #             model="glm-4",
        #             temperature=self.temperature
        #         )
        #         self.model_name = "glm-4"
        #         print("✅ 使用智谱AI GLM-4 模型")
        #         return
        #     except Exception as e:
        #         print(f"⚠️  智谱AI 初始化失败: {e}")

        # 4. 使用HuggingFace（免费但较慢）
        self.model_name = "HuggingFace-Free"
        print("⚠️  使用 HuggingFace 免费模型（响应可能较慢）")

    def _query_huggingface(self, prompt: str) -> str:
        """使用HuggingFace免费推理API作为备选"""
        import requests
        
        hf_model = os.getenv("HF_MODEL", "Qwen/Qwen2.5-0.5B-Instruct")
        hf_url = f"https://api-inference.huggingface.co/models/{hf_model}"
        
        headers = {"Content-Type": "application/json"}
        
        # Qwen聊天格式
        full_prompt = f"<|im_start|>system\n你是一个智能助手，请根据文档内容回答问题。\n<|im_end|>\n<|im_start|>user\n{prompt}\n<|im_end|>\n<|im_start|>assistant\n"
        
        payload = {
            "inputs": full_prompt,
            "parameters": {
                "max_new_tokens": 300,
                "temperature": self.temperature,
                "do_sample": False,
                "return_full_text": False
            }
        }

        try:
            response = requests.post(hf_url, json=payload, headers=headers, timeout=120)
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    text = result[0].get("generated_text", "")
                    return str(text).strip() if text else "[生成结果为空]"
            elif response.status_code == 503:
                return "[模型正在加载中，请等待1-2分钟后重试]"
            else:
                return f"[API错误: {response.status_code}]"
        except requests.exceptions.Timeout:
            return "[请求超时， HuggingFace免费模型响应较慢，请重试或配置API Key]"
        except Exception as e:
            return f"[请求失败: {str(e)}]"
        
        return "[未知错误]"

    def generate(self, question: str, context: str) -> str:
        """生成答案 - 如果没有可用LLM，返回None让上层使用fallback"""
        if not self.llm:
            # 没有可用LLM，返回None
            return None
            
        prompt = SYSTEM_PROMPT.format(context=context, question=question)
        
        # 使用LangChain LLM
        try:
            from langchain_core.messages import HumanMessage, SystemMessage
            import concurrent.futures
            
            # 判断是否是Chat模型（需要消息列表格式）
            messages = [
                SystemMessage(content="你是一个智能文档问答助手。"),
                HumanMessage(content=prompt)
            ]
            
            # 使用线程池添加超时处理
            with concurrent.futures.ThreadPoolExecutor() as executor:
                future = executor.submit(self.llm.invoke, messages)
                try:
                    response = future.result(timeout=30)  # 30秒超时
                    if hasattr(response, 'content'):
                        result = str(response.content)
                    else:
                        result = str(response)
                    return result if result else None
                except concurrent.futures.TimeoutError:
                    print("⚠️  LLM调用超时(30秒)")
                    return None
                
        except Exception as e:
            print(f"⚠️  LLM调用失败: {e}")
            return None

    def __call__(self, state: GenerationState) -> GenerationState:
        """根据问题和上下文生成回答"""
        question = state["question"]
        context = state["context"]
        
        answer = self.generate(question, context)
        
        return {
            "question": question,
            "context": context,
            "documents": state["documents"],
            "answer": answer
        }


# 兼容旧接口
GeneratorNode = SmartGenerator
