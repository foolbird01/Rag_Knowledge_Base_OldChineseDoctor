import os
from dotenv import load_dotenv

load_dotenv()
# 加载 .env 文件，获取 API Key

from langchain_core.documents import Document
# Document 是 LangChain 的文档对象，包含 page_content（文本内容）
# 和 metadata（元数据，如来源文件名等）

from langchain_core.output_parsers import StrOutputParser
# StrOutputParser = 字符串输出解析器
# 作用：把大模型的输出（AIMessage 对象）转成纯字符串
# 为什么需要：LangChain 内部传递的是消息对象，但最终给用户看的应该是字符串

from langchain_core.runnables import RunnablePassthrough, RunnableWithMessageHistory, RunnableLambda
# RunnablePassthrough    → 透传，把输入原封不动地传给下一步
# RunnableWithMessageHistory → 给 Chain 加上聊天历史功能
# RunnableLambda         → 把普通 Python 函数包装成 Runnable（可串联的组件）

from file_history_store import get_history
# 导入获取聊天历史的函数

from vector_stores import VectorStoreService
# 导入向量存储服务

from langchain_community.embeddings import DashScopeEmbeddings

import config_data as config

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
# ChatPromptTemplate    → 聊天提示词模板，定义"系统提示+用户输入"的格式
# MessagesPlaceholder   → 占位符，用来插入动态内容（如聊天历史）

from langchain_community.chat_models.tongyi import ChatTongyi
# ChatTongyi = 通义千问的 LangChain 封装
# 为什么用通义千问：这是阿里云的国产大模型，中文能力强，API 价格便宜

def print_prompt(prompt):
    """打印prompt用于调试，处理Windows GBK编码问题"""
    try:
        print("=" * 20)
        content = prompt.to_string()
        try:
            print(content)
        except UnicodeEncodeError:
            # Windows 控制台默认用 GBK 编码，有些 Unicode 字符打不出来
            # 用 replace 模式：打不出来的字符用 ? 替代，至少不崩溃
            print(content.encode('gbk', errors='replace').decode('gbk'))
        print("=" * 20)
    except Exception as e:
        pass  # 打印出错不影响主流程
    return prompt
    # 为什么返回 prompt：因为要串联进 Chain
    # Chain 里每一步的输出是下一步的输入
    # print_prompt 接收 prompt、打印它、再原样返回，不改变数据流


class RagService(object):
    def __init__(self):
        # ---- 第1步：初始化向量检索服务 ----
        dashscope_api_key = os.getenv("DASHSCOPE_API_KEY")
        if not dashscope_api_key:
            raise ValueError("未找到 DASHSCOPE_API_KEY 环境变量，请检查 .env 文件")

        self.vector_service = VectorStoreService(
            embedding=DashScopeEmbeddings(
                model=config.embedding_model_name,        # "text-embedding-v4"
                dashscope_api_key=dashscope_api_key
            )
        )
        # 创建向量服务
        # 使用 VectorStoreService 封装向量数据库操作
        #
        # 好处：
        # 1. 统一项目中的检索接口，所有地方都用 vector_service.get_retriever()
        # 2. 集中管理检索配置（top_k、过滤条件等）
        # 3. 方便添加缓存、日志、监控等中间件逻辑
        # 4. 未来如果更换向量数据库，修改点相对集中（但还是要改这里的代码）
        #
        # 注意：如果要做到真正的"插件化"，应该传入 vector_store 实例而不是在内部创建
        # 当前设计适合快速原型，大型项目可能需要重构

        # ---- 第2步：定义提示词模板 ----
        self.prompt_template = ChatPromptTemplate.from_messages(
            [
                ("system",
                 "你是一位精通中医的专家，具有丰富的中医理论和临床经验。"
                 "请根据我提供的中医知识库参考资料，用专业但易懂的语言回答用户的问题。"
                 "如果知识库中没有找到相关的参考答案，或者用户问题与中医知识库无关，"
                 "请直接回答「抱歉，我的中医知识库中没有这方面的信息，建议您另寻高明。」"
                 "参考资料：{context}。"),
                # system 消息：设定 AI 的角色和行为规则
                # {context} 是占位符，运行时会被替换为检索到的知识库内容
                # 为什么要"如果没找到就说没有"：防止大模型胡编乱造（幻觉问题）

                ("system", "用户的对话历史记录："),
                # 第二条 system 消息：说明后面跟着的是历史记录
                # 这只是个提示文字，让大模型知道下面的内容是对话历史

                MessagesPlaceholder("history"),
                # MessagesPlaceholder → 消息占位符
                # 运行时会被替换为实际的聊天历史消息列表
                # "history" 是键名，对应 RunnableWithMessageHistory 的配置

                ("user", "请回答我的中医问题：{input}")
                # user 消息：用户的实际提问
                # {input} 会被替换为用户输入的问题
            ]
        )
        # 为什么模板要这样设计：
        # 1. 先告诉 AI "你是谁"（system 角色）
        # 2. 给 AI 参考资料（{context}），让它基于资料回答
        # 3. 给 AI 对话历史（history），让它知道之前聊了什么
        # 4. 最后放用户的当前问题（{input}）

        # ---- 第3步：初始化大模型 ----
        self.chat_model = ChatTongyi(model=config.chat_model_name)
        # "qwen3-max" 是通义千问的高性能版本

        # ---- 第4步：组装链 ----
        self.chain = self.__get_chain()
        # __ 开头的方法是"私有方法"（Python 约定，不是强制）
        # 只在类内部使用

    def __get_chain(self):
        """获取最终的执行链"""

        retriever = self.vector_service.get_retriever()
        # 获取向量检索器（前面 VectorStoreService 封装好的）

        def format_document(docs: list[Document]):
            """把检索到的文档列表格式化成一段文本"""
            if not docs:
                return "无相关参考资料"
                # 没有检索到任何相关文档

            formatted_str = ""
            for doc in docs:
                formatted_str += f"文档片段：{doc.page_content}\n文档元数据：{doc.metadata['source']}\n\n"
                # page_content = 文档的文本内容
                # metadata = 元数据（来源文件名、时间等）
            return formatted_str

        def format_for_retriever(value: dict) -> str:
            """从输入字典中提取用户问题，传给检索器"""
            return value["input"]
            # value 是 {"input": "用户问题", "history": [...]}
            # 检索器只需要用户问题，不需要历史记录

        def format_for_prompt_template(value):
            """调整数据格式，适配提示词模板的输入要求"""
            # value = {"input": {"input": "用户问题", "history": [...]}, "context": "检索结果"}
            # 需要变成 {"input": "用户问题", "context": "检索结果", "history": [...]}
            new_value = {}
            new_value["input"] = value["input"]["input"]
            new_value["context"] = value["context"]
            new_value["history"] = value["input"]["history"]
            return new_value

        # ============================================================
        # 组装 LangChain 链（核心！）
        # 获取用户输入-RunnableLambda格式化提取用户输入-检索器检索-检测到的文本组装成字符串-适配提示词模板（调整一下字符串的格式）
        #填充提示词模板-（可选）打印提示词看看有没有编码问题-传给大模型-格式化大模型的回答-展示给前端
        # ============================================================
        chain = (
            {
                "input": RunnablePassthrough(),
                # RunnablePassthrough() = 把输入原封不动传下去
                # 输入是 {"input": "用户问题", "history": [...]}

                "context": RunnableLambda(format_for_retriever) | retriever | format_document
                # 这是一个子管道：
                # 1. RunnableLambda(format_for_retriever) → 从字典中提取用户问题
                # 2. retriever → 用问题去知识库检索相关文档
                # 3. format_document → 把文档列表格式化成文本
                #
                # | 管道符号：把前一步的输出作为后一步的输入
                # 就像水管一样，数据从一头流到另一头
            }
            | RunnableLambda(format_for_prompt_template)
            # 调整数据格式，适配提示词模板

            | self.prompt_template
            # 填充提示词模板（把 {input}、{context}、{history} 替换成实际值）

            | print_prompt
            # 打印提示词（调试用，不影响数据流）

            | self.chat_model
            # 调用通义千问大模型，生成回答

            | StrOutputParser()
            # 把大模型的输出转成纯字符串
        )
        # 整条链的数据流：
        # {"input": "肾虚怎么办", "history": [...]}
        #     ↓
        # {"input": {...}, "context": "检索到的知识..."}
        #     ↓
        # {"input": "肾虚怎么办", "context": "检索到的知识...", "history": [...]}
        #     ↓
        # ChatPromptValue（填充好的提示词）
        #     ↓
        # AIMessage（大模型的回答）
        #     ↓
        # "肾虚分为肾阳虚和肾阴虚..."（纯字符串）

        conversation_chain = RunnableWithMessageHistory(
            chain,
            get_history,
            # 获取聊天历史的函数（根据 session_id 返回历史对象）

            input_messages_key="input",
            # 输入中，哪个键是用户的新消息

            history_messages_key="history",
            # 提示词模板中，哪个键是聊天历史
        )
        # RunnableWithMessageHistory 的作用：
        # 1. 每次调用前，自动从 get_history 读取历史消息
        # 2. 把历史消息注入到 chain 的 history 字段
        # 3. 调用完成后，自动把新的用户消息和AI回答存入历史
        # 你不需要手动管理历史，它全帮你搞定了
        return conversation_chain

# ============================================================
# 测试代码
# ============================================================
if __name__ == '__main__':
    session_config = {
        "configurable": {
            "session_id": "user_001",
        }
    }
    # session_id 用来区分不同用户的对话历史

    res = RagService().chain.invoke({"input": "我之前问了什么"}, session_config)
    # invoke() = 同步调用整条链
    # 传入 {"input": "问题"} + session_config（告诉它用哪个会话的历史）
    print(res)