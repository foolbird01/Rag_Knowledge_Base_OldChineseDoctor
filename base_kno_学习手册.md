# 📚 base\_kno 项目逐行拆解学习手册

> 写给小白的代码学习笔记，每个模块都会解释：**为什么这样写** + **每行代码的作用**

***

## 🗂️ 项目总览

```
base_kno/
├── config_data.py          ← 🎛️ 配置中心（所有参数集中管理）
├── knowledge_base.py       ← 📚 知识库服务（存入/查询/删除知识）
├── vector_stores.py        ← 🔍 向量存储服务（封装 Chroma 向量库）
├── file_history_store.py   ← 💬 聊天历史存储（保存对话记录到文件）
├── rag.py                  ← 🧠 RAG 服务（检索+生成的核心流程）
├── app_chat.py             💬 聊天界面（Streamlit 网页）
├── app_upload.py           📤 上传界面（Streamlit 网页）
├── proxy_server.py         🔄 HTTP 代理（转发请求，辅助功能）
├── chroma_db_new/          💾 Chroma 向量数据库文件（本地存储）
├── chat_history/           💾 聊天记录文件（本地存储）
└── assets/                 🖼️ 图片等资源
```

**学习顺序建议**：`config_data.py` → `vector_stores.py` → `knowledge_base.py` → `file_history_store.py` → `rag.py` → `app_upload.py` → `app_chat.py` → `proxy_server.py`

***

## 1️⃣ config\_data.py — 配置中心

### 为什么要有这个文件？

> 项目里很多地方都要用到同样的参数（比如数据库路径、模型名称）。如果每个文件都写死一遍，改的时候要改好几个地方，很容易漏。所以把所有配置集中到一个文件，其他文件 `import config_data as config` 就能用了。

### 逐行注释

```Python
# ============================================================
# MD5 去重文件的路径
# 用途：记录已经入库过的文本的 MD5 值，防止重复入库
# ============================================================
md5_path = "./md5.text"
# 为什么：每次上传文本时，先算一个 MD5（就像给文本生成一个"指纹"）
# 然后去这个文件里查——指纹有没有出现过？出现过就说明入库了，跳过
# 这比直接比对全文要快得多（MD5 是固定 32 位的短字符串）

# ============================================================
# Chroma 向量数据库配置
# ============================================================
import os

_collection_name = "rag"
# 为什么叫 "rag"：这是 Chroma 里的"表名"（collection 类似数据库的表）
# 一个 collection 存一类数据，这里存的是 RAG 用的知识

_persist_directory = "./chroma_db_new"
# 数据库文件存到本地的哪个文件夹
# 为什么：Chroma 支持内存模式（重启数据没了）和持久化模式（存磁盘）
# 这里用持久化，所以指定一个文件夹路径

# 确保目录存在（如果不存在就创建）
os.makedirs(_persist_directory, exist_ok=True)
# exist_ok=True 的意思：如果目录已经存在，不报错，直接跳过
# 为什么：首次运行时目录不存在，需要创建；后续运行目录已存在，不能报错

# 把"私有变量"（带下划线的）暴露出去，给其他模块用
collection_name = _collection_name
persist_directory = _persist_directory
# 为什么这样写：_开头表示"内部用的"，不希望别人直接改
# 然后赋值给没有下划线的变量，是 Python 的一种"保护性编程"习惯
# 虽然在 Python 里不是强制的，但这是个好习惯

# ============================================================
# 文本分割器（Splitter）配置
# ============================================================
chunk_size = 1000
# 每个文本块的最大字符数
# 为什么：一整本书太长，直接存进去检索效果很差
# 就像你背书不可能一整本背，而是分成一段一段的
# 1000 个字符大概是一两段话的长度

chunk_overlap = 100
# 相邻文本块之间的重叠字符数
# 为什么：如果按 1000 字切割，可能会把一句话从中间切开
# 比如"肾虚分为肾阳虚和肾阴虚，"切成"肾虚分为肾阳虚"和"肾阴虚，"
# 重叠 100 字，前一块的末尾和后一块的开头有 100 字重复
# 这样检索时不会因为切分位置丢失上下文

separators = ["\n\n", "\n", ".", "!", "?", "。", "！", "？", " ", ""]
# 分割的优先顺序：先尝试按双换行（段落）切 → 单换行 → 句号 → 感叹号 → …
# 为什么：优先按自然段落切，语义最完整。实在不行才按字符切
# 比如一段 800 字的段落，如果 chunk_size=1000，那就整段保留，不用切
# 但一段 2000 字的段落，就先按 \n\n 切成子段落

max_spliter_char_number = 1000
# 文本分割阈值：如果文本长度 <= 这个值，就不分割，直接整块存
# 为什么：很短的文本（比如一条笔记）没必要切，切了反而破坏完整性

# ============================================================
# 检索配置
# ============================================================
top_k_documents = 3
# 检索时返回最相似的 k 个文档块
# 为什么：用户问一个问题，可能有好几段知识都相关
# 返回 3 段最相关的，给大模型参考。太多了会干扰，太少可能漏掉

# ============================================================
# 模型配置
# ============================================================
embedding_model_name = "text-embedding-v4"
# 嵌入模型名称（阿里云 DashScope 的文本向量化模型）
# 作用：把文字转成向量（一组数字），方便做相似度搜索
# 比如 "肾虚" 和 "肾阳虚" 的向量会比较接近，搜索时能匹配上

chat_model_name = "qwen3-max"
# 聊天模型名称（通义千问 Qwen3-Max）
# 作用：最终生成回答的大模型

# ============================================================
# 会话配置
# ============================================================
session_config = {
    "configurable": {
        "session_id": "user_001",
    }
}
# LangChain 的会话配置，session_id 用来区分不同用户的对话历史
# 为什么：多用户时，每个人的聊天记录要分开，不能串
# 这里硬编码了 user_001，实际项目应该动态生成
```

***

## 2️⃣ vector\_stores.py — 向量存储服务

### 为什么要有这个文件？

> Chroma 向量库的操作（创建连接、获取检索器）被封装成一个类。其他模块（如 `rag.py`）只需要 `VectorStoreService(embedding=xxx)` 就能用，不需要关心 Chroma 的内部细节。这就是**封装**的思想。

### 逐行注释

```python
from langchain_chroma import Chroma
# 从 langchain_chroma 包导入 Chroma 类
# Chroma 是一个向量数据库，能存"文本→向量"的映射
# LangChain 提供了对 Chroma 的封装，让我们用 Python 对象的方式操作它
# 不需要手写 SQL 或者直接调 Chroma 的 API

import config_data as config
# 导入配置文件，拿到 collection_name、persist_directory 等参数

class VectorStoreService(object):
    # 定义一个类，封装向量库的操作
    # 为什么用类：把数据和功能绑在一起，创建一个实例就能反复使用
    # 比如创建一次连接，之后一直用这个连接检索

    def __init__(self, embedding):
        """
        :param embedding: 嵌入模型的传入
        为什么 embedding 从外面传入？
        → 因为不同的地方可能用不同的嵌入模型
        → 让调用者决定用哪个模型，而不是在这个类里写死
        → 这叫"依赖注入"（Dependency Injection），是很好的设计习惯
        """
        self.embedding = embedding
        # 保存嵌入模型实例到 self，后面创建检索器时会用到

        self.vector_store = Chroma(
            collection_name=config.collection_name,    # 表名，和知识库用同一个
            embedding_function=self.embedding,          # 嵌入函数，用来把文本转向量
            persist_directory=config.persist_directory, # 数据库文件存储路径
        )
        # 创建 Chroma 向量库的连接实例
        # 如果 persist_directory 下已有数据，会自动加载
        # 如果没有，会创建新的 collection
        #
        # 为什么传 embedding_function：
        # Chroma 存的是向量，检索时要把查询文本也转成向量才能做相似度比较
        # 所以 Chroma 需要知道"用哪个模型来转向量"

    def get_retriever(self):
        """返回向量检索器，方便加入 chain"""
        return self.vector_store.as_retriever(search_kwargs={"k": config.top_k_documents})
        # as_retriever() 把 Chroma 对象转成 LangChain 的 Retriever 接口
        # Retriever 是 LangChain 的标准接口，可以无缝接入 Chain
        #
        # search_kwargs={"k": 3} 意思是：检索时返回最相似的 3 个文档块
        # k=3 来自 config_data.py 里的 top_k_documents = 3
        #
        # 为什么不直接用 self.vector_store.similarity_search()：
        # 因为 Retriever 是 LangChain Chain 的标准组件，可以和 Prompt、LLM 串联
        # 而 similarity_search 只是返回结果，不能直接串进 Chain


# ============================================================
# 测试代码：直接运行本文件时执行
# ============================================================
if __name__ == '__main__':
    from langchain_community.embeddings import DashScopeEmbeddings
    # 在测试时才导入，正式使用时由调用方传入

    retriever = VectorStoreService(
        DashScopeEmbeddings(model="text-embedding-v4")
    ).get_retriever()
    # 创建服务实例，获取检索器

    res = retriever.invoke("我的身高180，尺码推荐")
    # 测试检索：用一个问题去知识库里搜相关文档
    # invoke() 是 LangChain Retriever 的标准调用方法

    print(res)
```

***

## 3️⃣ knowledge\_base.py — 知识库服务

### 为什么要有这个文件？

> 这是知识库的"管理员"。负责把文本存进向量库（`upload_by_str`）、查看已有哪些文件（`list_files`）、删除文件（`delete_file`）。还用 MD5 做了去重，防止同一段内容被存两遍。

### 逐行注释

```python
"""
知识库
"""
import os
from dotenv import load_dotenv

# 加载 .env 文件中的环境变量
load_dotenv()
# 为什么：API Key 不能写死在代码里（不安全，且不同环境可能不同）
# .env 文件内容如：DASHSCOPE_API_KEY=sk-xxxx
# load_dotenv() 把这些键值对加载到 os.environ 里
# 之后用 os.getenv("DASHSCOPE_API_KEY") 就能拿到

import config_data as config
import hashlib
# hashlib 用来计算 MD5 哈希值
# MD5 能把任意长度的文本变成一个固定的 32 位十六进制字符串
# 比如 "周杰伦" → "7a8941058aaf4df5147042ce104568da"
# 用途：快速判断两段文本是否相同（不用逐字比较）

from langchain_chroma import Chroma
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from datetime import datetime


# ============================================================
# MD5 去重辅助函数
# ============================================================

def check_md5(md5_str: str):
    """检查传入的MD5字符串是否已经被处理过了
       return False → 未处理，True → 已处理
    """
    if not os.path.exists(config.md5_path):
        # 如果 md5.text 文件不存在，说明从来没有入库过
        open(config.md5_path, 'w', encoding='utf-8').close()
        # 创建一个空文件，方便后续追加写入
        # .close() 必须调用，否则文件句柄不会释放
        return False
    else:
        # 文件存在，逐行读取，看有没有匹配的 MD5
        for line in open(config.md5_path, 'r', encoding='utf-8').readlines():
            line = line.strip()  # 去掉每行前后的空格和换行符
            if line == md5_str:
                return True   # 找到了，说明这段文本已经入库过
        return False
        # 遍历完都没找到，说明没入库过


def save_md5(md5_str: str):
    """将传入的md5字符串，记录到文件内保存"""
    with open(config.md5_path, 'a', encoding="utf-8") as f:
        # 'a' 模式 = append（追加），不会覆盖已有内容
        f.write(md5_str + '\n')
        # 每个 MD5 占一行，方便后续逐行读取


def get_string_md5(input_str: str, encoding='utf-8'):
    """将传入的字符串转换为md5字符串"""

    # 第1步：将字符串转换为 bytes（字节数组）
    str_bytes = input_str.encode(encoding=encoding)
    # MD5 算法接受的是字节数据，不是字符串
    # encode() 把字符串按指定编码转成字节

    # 第2步：创建 MD5 对象，计算哈希
    md5_obj = hashlib.md5()       # 得到 MD5 对象
    md5_obj.update(str_bytes)     # 传入要计算的字节数据
    md5_hex = md5_obj.hexdigest() # 得到 32 位十六进制的 MD5 字符串
    # hexdigest() = hex + digest，输出十六进制格式的摘要

    return md5_hex


# ============================================================
# 知识库服务类
# ============================================================

class KnowledgeBaseService(object):
    def __init__(self):
        # 如果数据库文件夹不存在则创建
        os.makedirs(config.persist_directory, exist_ok=True)

        # 从环境变量获取 API Key
        dashscope_api_key = os.getenv("DASHSCOPE_API_KEY")
        if not dashscope_api_key:
            raise ValueError("未找到 DASHSCOPE_API_KEY 环境变量，请检查 .env 文件")
        # 为什么检查：没有 API Key 就无法调用嵌入模型，程序会报错
        # 提前检查并给出友好提示，比后面报一堆乱码错误好得多

        self.chroma = Chroma(
            collection_name=config.collection_name,      # 数据库表名
            embedding_function=DashScopeEmbeddings(
                model=config.embedding_model_name,       # 嵌入模型
                dashscope_api_key=dashscope_api_key      # API Key
            ),
            persist_directory=config.persist_directory,   # 本地存储文件夹
        )
        # 创建 Chroma 向量库实例
        # 注意：这里直接在类里创建 Chroma 和 Embedding，
        # 而 vector_stores.py 是从外部传入 Embedding
        # 两种写法都可以，这个项目里两处用了不同风格

        self.spliter = RecursiveCharacterTextSplitter(
            chunk_size=config.chunk_size,             # 分割后每个块最大 1000 字符
            chunk_overlap=config.chunk_overlap,       # 相邻块重叠 100 字符
            separators=config.separators,             # 优先按什么符号切
            length_function=len,                      # 用 Python 的 len() 统计长度
        )
        # RecursiveCharacterTextSplitter = 递归字符文本分割器
        # "递归"的意思：先尝试用第一个分隔符（\n\n）切，
        # 如果切出来还是太长，就用第二个分隔符（\n）继续切，以此类推

    def upload_by_str(self, data: str, filename):
        """将传入的字符串，进行向量化，存入向量数据库中"""

        # ---- 第1步：MD5 去重检查 ----
        md5_hex = get_string_md5(data)
        # 算出这段文本的"指纹"

        if check_md5(md5_hex):
            return "[Repeat] 内容已存在知识库"
        # 如果指纹已经记录过，说明这段文本入库了，跳过
        # 为什么去重：同一个文件上传两次，不应该在库里存两份

        # ---- 第2步：文本分割 ----
        if len(data) > config.max_spliter_char_number:
            # 文本超过阈值（1000字），需要分割
            knowledge_chunks: list[str] = self.spliter.split_text(data)
            # split_text() 返回一个字符串列表，每个元素是一个文本块
            # 比如 3000 字的文本可能被切成 3-4 个块
        else:
            # 文本很短，不需要分割
            knowledge_chunks = [data]
            # 直接放在列表里，列表只有一个元素

        # ---- 第3步：为每个块创建元数据 ----
        metadata_list = []
        for i, chunk in enumerate(knowledge_chunks):
            chunk_metadata = {
                "source": filename,               # 来源文件名
                "create_time": datetime.now()     # 创建时间
                    .strftime("%Y-%m-%d %H:%M:%S"),
                "operator": "用户",                # 操作人
                "chunk_index": i,                  # 这是第几个块（从0开始）
                "total_chunks": len(knowledge_chunks)  # 总共多少块
            }
            metadata_list.append(chunk_metadata)
        # 为什么需要元数据：
        # 检索结果返回时，你需要知道"这段文字来自哪个文件"
        # 就像查资料时你要标注引用来源一样

        # ---- 第4步：存入向量库 ----
        self.chroma.add_texts(
            knowledge_chunks,      # 要存储的文本列表
            metadatas=metadata_list, # 每个文本对应的元数据
        )
        # add_texts() 做了什么：
        # 1. 调用 DashScopeEmbeddings 把每个 chunk 转成向量
        # 2. 把 [文本, 向量, 元数据] 一起存入 Chroma
        # 3. 自动持久化到 persist_directory

        # ---- 第5步：记录 MD5 ----
        save_md5(md5_hex)
        # 把这段文本的指纹存起来，下次再传同样的内容就能识别

        return "[Success]内容已经成功载入向量库"

    def list_files(self):
        """获取已上传的文件列表"""
        all_docs = self.chroma.get()
        # get() 不传参数 = 获取库里所有文档
        # 返回一个字典，包含 ids、documents、metadatas 等键

        sources = set()
        # set() = 集合，自动去重
        # 为什么用集合：同一个文件被切成多个块，source 都一样
        # 用集合可以自动去重，只保留唯一的文件名

        for doc in all_docs.get('metadatas', []):
            # 遍历所有文档的元数据
            if doc and 'source' in doc:
                sources.add(doc['source'])
                # 把文件名加入集合

        return sorted(list(sources))
        # sorted() 排序，让文件列表按字母顺序显示，更整齐

    def delete_file(self, filename: str):
        """删除指定文件的所有文档"""
        all_docs = self.chroma.get()
        # 先获取所有文档

        ids_to_delete = []
        for i, doc in enumerate(all_docs.get('metadatas', [])):
            # enumerate() 同时拿到索引 i 和值 doc
            if doc and doc.get('source') == filename:
                # 找到属于这个文件的所有文档块
                ids_to_delete.append(all_docs['ids'][i])
                # 记录它们的 ID，后面批量删除

        if ids_to_delete:
            self.chroma.delete(ids=ids_to_delete)
            # 按 ID 批量删除
            return f"[Success] 已删除文件: {filename}，共 {len(ids_to_delete)} 个文档块"
        else:
            return f"[Warning] 文件 {filename} 不存在于知识库中"


# ============================================================
# 测试代码
# ============================================================
if __name__ == '__main__':
    service = KnowledgeBaseService()
    r = service.upload_by_str("流星", "testfile")
    # 测试：把"流星"这两个字存入知识库，来源标记为 "testfile"
    print(r)
```

***

## 4️⃣ file\_history\_store.py — 聊天历史存储

### 为什么要有这个文件？

> 大模型本身没有记忆（每次对话都是独立的），但用户聊天时希望 AI 记住之前说过什么。这个文件把聊天记录存到本地文件里，每次对话时自动读取历史，实现"记忆"功能。

### 逐行注释

```python
import os
import json
from langchain_core.chat_history import BaseChatMessageHistory
# BaseChatMessageHistory 是 LangChain 定义的"聊天历史"抽象基类
# 你必须实现它的几个方法，LangChain 才能正确使用你的存储方式

from langchain_core.messages import BaseMessage, message_to_dict, messages_from_dict
# BaseMessage    → 消息的基类（一条消息就是一个 BaseMessage 对象）
# message_to_dict → 把消息对象转成字典（方便存成 JSON）
# messages_from_dict → 把字典转回消息对象（方便从 JSON 恢复）

from typing import Sequence
# Sequence = 序列类型（类似 list 或 tuple）


def get_history(session_id):
    """根据 session_id 获取对应的聊天历史对象"""
    return FileChatMessageHistory(session_id, "./chat_history")
    # 每个用户的对话历史存在 ./chat_history/user_001 这样的文件里
    # 不同 session_id 对应不同的文件，互不干扰


class FileChatMessageHistory(BaseChatMessageHistory):
    # 继承 LangChain 的基类，实现基于文件的聊天历史存储
    # 为什么继承：LangChain 的 RunnableWithMessageHistory 需要这个接口
    # 你可以实现各种存储方式（文件、数据库、Redis 等），
    # 只要符合这个接口，LangChain 就能用

    def __init__(self, session_id, storage_path):
        self.session_id = session_id
        self.storage_path = storage_path
        # 完整的文件路径 = 存储目录 + session_id
        self.file_path = os.path.join(self.storage_path, self.session_id)
        # 比如 "./chat_history/user_001"

        # 确保文件夹存在
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
        # os.path.dirname() 取目录部分
        # 比如 "./chat_history/user_001" 的目录是 "./chat_history"

    def add_messages(self, messages: Sequence[BaseMessage]) -> None:
        """添加新消息到历史记录"""
        # Sequence[BaseMessage] → BaseMessage 的序列（类似 list[BaseMessage]）

        all_messages = list(self.messages)
        # self.messages 是下面定义的 @property，读取已有消息
        # list() 把它转成普通列表，方便操作

        all_messages.extend(messages)
        # extend() 把新消息追加到已有消息后面
        # 为什么不是 append：append 会把整个列表当一个元素加进去
        # extend 会把列表里的每个元素逐个加进去

        new_messages = [message_to_dict(message) for message in all_messages]
        # 列表推导式：把每个消息对象转成字典
        # message_to_dict() 返回类似这样的字典：
        # {"type": "human", "data": {"content": "你好", ...}}
        # 为什么转字典：因为 JSON 只能存基本类型（字符串、数字、列表、字典），
        # 不能直接存 Python 对象

        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(new_messages, f)
        # 把所有消息（字典列表）写成 JSON 文件
        # "w" 模式 = 覆盖写入（每次都重写整个文件）
        # 为什么不是追加：因为消息可能被修改（比如删除某些消息），
        # 重新写一遍比处理增量更新简单得多

    @property
    # @property 装饰器：把方法变成属性
    # 调用方式：obj.messages（不需要括号）
    # 好处：看上去像在访问一个变量，但实际执行的是方法逻辑

    def messages(self) -> list[BaseMessage]:
        """读取历史消息"""
        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                message_data = json.load(f)
                # json.load() 把 JSON 文件读成 Python 对象（列表套字典）
                return messages_from_dict(message_data)
                # 把字典列表转回 BaseMessage 对象列表
        except (FileNotFoundError, json.JSONDecodeError):
            # FileNotFoundError → 文件不存在（第一次对话，还没有历史记录）
            # JSONDecodeError → 文件存在但内容损坏（比如手动清空了文件）
            return []
            # 返回空列表，相当于"没有历史消息"

    def clear(self) -> None:
        """清空聊天历史"""
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump([], f)
        # 写入一个空列表，相当于清空所有消息
```

***

## 5️⃣ rag.py — RAG 核心服务（重点！）

### 为什么要有这个文件？

> 这是整个项目的**大脑**。RAG（检索增强生成）= 先检索相关知识，再让大模型生成回答。这个文件把检索器、提示词模板、大模型、聊天历史串联成一条"链"（Chain），实现完整的问答流程。

### 逐行注释

```python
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
        # 创建向量服务，传入嵌入模型
        # 这里用 VectorStoreService 而不是直接用 Chroma
        # 好处：如果以后换数据库（比如 FAISS），只需要改 VectorStoreService 内部

        # ---- 第2步：定义提示词模板 ----
        self.prompt_template = ChatPromptTemplate.from_messages(
            [
                ("system",
                 "你是一位精通中医的专家，具有丰富的中医理论和临床经验。"
                 "请根据我提供的中医知识库参考资料，用专业但易懂的语言回答用户的问题。"
                 "如果知识库中没有找到相关的参考答案，或者用户问题与中医知识库无关，"
                 "请直接回答「抱歉，我的中医知识库中没有这方面的信息，建议您咨询专业中医师。」"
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
                formatted_str += f"文档片段：{doc.page_content}\n文档元数据：{doc.metadata}\n\n"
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
```

***

## 6️⃣ app\_upload.py — 知识库上传界面

### 为什么要有这个文件？

> 用户需要一个网页来上传中医文档。这个文件用 Streamlit 做了一个简单的上传页面：选文件 → 自动读取内容 → 存入知识库 → 显示结果。还支持查看已上传的文件列表和删除文件。

### 逐行注释

```python
"""
基于Streamlit完成WEB网页上传服务

Streamlit ： 当WEB页面元素变化，则代码重新执行一遍，无法维护状态
"""
# ↑ 这是 Streamlit 最重要的特性！
# 每次用户在页面上做任何操作（点按钮、输文字、选文件），
# Streamlit 都会从头到尾重新执行一遍整个脚本
# 所以"普通变量"的值会丢失——每次重新执行都回到初始值
# 这就是为什么要用 st.session_state 来保存状态

import streamlit as st
# Streamlit = 一个 Python 库，让你用纯 Python 写网页
# 不需要 HTML、CSS、JavaScript
# 只需 Python 代码就能做出交互式网页

import time
from knowledge_base import KnowledgeBaseService


# ============================================================
# 页面标题
# ============================================================
st.title("知识库更新服务")
# st.title() 在网页上显示一个大标题（H1）

# ============================================================
# 文件上传组件
# ============================================================
uploader_file = st.file_uploader(
    "请上传TXT文件",               # 上传框的提示文字
    type=['txt'],                   # 只允许上传 .txt 文件
    accept_multiple_files=False,    # False = 一次只能上传一个文件
)
# st.file_uploader() 创建一个文件上传框
# 返回值：如果用户选了文件，返回一个 UploadedFile 对象；否则返回 None

# ============================================================
# 初始化知识库服务（用 session_state 保存，避免每次重新创建）
# ============================================================
if "service" not in st.session_state:
    # st.session_state 是一个字典，Streamlit 会在每次重运行时保留它的值
    # 为什么：因为 Streamlit 每次交互都会重新执行整个脚本
    # 如果每次都创建新的 KnowledgeBaseService，会很慢（要连接数据库）
    st.session_state["service"] = KnowledgeBaseService()

# ============================================================
# 处理文件上传
# ============================================================
if uploader_file is not None:
    # 用户已经选择了一个文件

    # 提取文件信息
    file_name = uploader_file.name     # 文件名
    file_type = uploader_file.type     # MIME 类型（如 "text/plain"）
    file_size = uploader_file.size / 1024  # 文件大小，转成 KB

    st.subheader(f"文件名:{file_name}")
    # st.subheader() 显示一个小标题（H2）

    st.write(f"格式:{file_type}  |  大小:{file_size:.2f}KB")
    # st.write() 显示普通文本
    # :.2f → 保留两位小数

    # 读取文件内容
    text = uploader_file.getvalue().decode("utf-8")
    # getvalue() 返回文件的原始字节（bytes）
    # decode("utf-8") 把字节转成字符串
    # 为什么：上传的文本文件需要解码才能变成字符串处理

    st.write(f"[DEBUG] 文件内容长度: {len(text)} 字符")
    st.write(f"[DEBUG] 开始上传...")
    # [DEBUG] 信息，方便开发时排查问题

    with st.spinner("载入知识库中。。。"):
        # st.spinner() 显示一个加载动画，直到 with 块执行完毕
        try:
            result = st.session_state["service"].upload_by_str(text, file_name)
            # 调用知识库服务的 upload_by_str 方法
            # 把文件内容存入向量库
            st.success(result)
            # st.success() 显示一个绿色的成功提示
        except Exception as e:
            st.error(f"上传失败: {e}")
            # st.error() 显示一个红色的错误提示

# ============================================================
# 显示已上传文件列表
# ============================================================
st.divider()
# st.divider() 显示一条分隔线

st.subheader("📁 已上传文件列表")

try:
    service = st.session_state.get("service")
    if service is None:
        # 如果 session_state 里没有 service（比如页面首次加载，还没上传过文件）
        service = KnowledgeBaseService()
        st.session_state["service"] = service

    files = service.list_files()
    # 获取已上传的文件名列表

    if files:
        st.write(f"共有 **{len(files)}** 个文件已上传")
        # **文字** = Markdown 加粗

        for i, filename in enumerate(files):
            col1, col2 = st.columns([4, 1])
            # st.columns() 创建多列布局
            # [4, 1] 是宽度比例：第一列占 4 份，第二列占 1 份

            with col1:
                st.write(f"📄 {i+1}. **{filename}**")

            with col2:
                if st.button("🗑️ 删除", key=f"delete_{filename}"):
                    # st.button() 创建一个按钮
                    # key 必须唯一！因为 Streamlit 用 key 区分不同的按钮
                    # 如果不传 key，多个按钮会混淆
                    # 这里用文件名作为 key 的一部分，确保唯一

                    with st.spinner(f"删除 {filename} 中..."):
                        try:
                            result = service.delete_file(filename)
                            st.success(result)
                            st.rerun()
                            # st.rerun() 强制重新执行整个脚本
                            # 为什么：删除文件后，列表应该立刻更新
                            # 但 Streamlit 不会自动刷新，需要手动触发
                        except Exception as e:
                            st.error(f"删除失败: {e}")
    else:
        st.info("暂无上传文件，请上传第一个知识库文档！")
        # st.info() 显示一个蓝色的信息提示

except Exception as e:
    st.error(f"获取文件列表失败: {e}")
```

***

## 7️⃣ app\_chat.py — 聊天界面

### 为什么要有这个文件？

> 这是用户直接使用的聊天界面。用 Streamlit 做了一个类似微信的聊天窗口，用户输入问题 → 系统检索知识库 → 大模型生成回答 → 显示在页面上。支持流式输出（打字机效果）和显示参考资料来源。

### 逐行注释

```python
import streamlit as st
from rag import RagService
import config_data as config
import time

# ============================================================
# 页面标题
# ============================================================
st.title("中医智能助手")
st.caption("基于中医知识库的智能问答系统")
# st.caption() 显示一行小字说明（灰色）

st.divider()

# ============================================================
# 初始化 session_state
# ============================================================
if "message" not in st.session_state:
    # message 存储所有聊天消息（用户 + AI）
    st.session_state["message"] = [
        {"role": "assistant", "content": "你好！我是中医智能助手，精通中医理论、诊断、养生等知识。\n\n有什么中医问题可以问我？"}
    ]
    # 初始消息：AI 的自我介绍
    # 为什么：页面刚打开时，应该有一句欢迎语，让用户知道这是什么

if "rag" not in st.session_state:
    # rag 存储 RAG 服务实例（避免每次重运行都重新创建）
    st.session_state["rag"] = RagService()

# ============================================================
# 显示历史消息
# ============================================================
for message in st.session_state["message"]:
    st.chat_message(message["role"]).write(message["content"])
# st.chat_message("user") 创建一个用户消息气泡（右侧）
# st.chat_message("assistant") 创建一个 AI 消息气泡（左侧）
# .write() 在气泡里写内容
# 为什么先循环显示历史：Streamlit 每次重运行都要重新渲染
# 如果不循环输出历史消息，页面上就看不到之前的对话

# ============================================================
# 用户输入
# ============================================================
prompt = st.chat_input("请输入您的中医问题...")
# st.chat_input() 在页面最底部创建一个输入框
# 返回值：用户输入的文本，如果没输入则返回 None

if prompt:
    # 用户输入了内容

    # ---- 第1步：显示用户消息 ----
    st.chat_message("user").write(prompt)
    # 在页面上显示用户的提问

    st.session_state["message"].append({"role": "user", "content": prompt})
    # 保存到消息历史

    # ---- 第2步：检索知识库 ----
    with st.spinner("检索知识库中..."):
        # st.spinner() 显示加载动画

        retriever = st.session_state["rag"].vector_service.get_retriever()
        # 获取检索器

        docs = retriever.invoke(prompt)
        # 用用户的问题去知识库里搜索相关文档
        # 返回一个文档列表，每个元素包含 page_content 和 metadata

        # ---- 显示引用的参考资料 ----
        if docs:
            with st.expander("📚 参考资料", expanded=False):
                # st.expander() 创建一个可折叠的区域
                # expanded=False 默认折叠，用户点击才展开
                # 为什么折叠：参考资料是给用户"看看"的，
                # 不应该占太多空间，折叠起来更整洁

                for i, doc in enumerate(docs):
                    st.markdown(f"**来源 {i+1}:**")
                    # st.markdown() 支持 Markdown 格式
                    # **文字** = 加粗

                    st.markdown(doc.page_content)
                    # 显示文档内容

                    if doc.metadata:
                        st.caption(f"元数据: {doc.metadata}")
                        # 显示元数据（来源文件名、时间等）

                    if i < len(docs) - 1:
                        st.divider()
                        # 每个来源之间加分隔线（最后一个不加）

    # ---- 第3步：判断是否找到了相关资料 ----
    no_context = all("无相关参考资料" in doc.page_content for doc in docs) if docs else True
    # all() → 所有元素都满足条件时返回 True
    # 如果所有文档的内容都是"无相关参考资料"，说明没搜到有用的信息
    # docs 为空（没搜到任何文档）也算没找到

    # ---- 第4步：生成 AI 回答 ----
    ai_res_list = []
    ai_placeholder = st.chat_message("assistant")
    # 先创建一个 AI 消息气泡（空的），后面往里填内容

    if no_context:
        # 没有找到相关资料
        ai_placeholder.info("抱歉，我的中医知识库中没有这方面的信息，建议您咨询专业中医师。")
        # st.info() 在气泡里显示蓝色提示框

        response_text = "抱歉，我的中医知识库中没有这方面的信息，建议您咨询专业中医师。"
    else:
        # 找到了相关资料，调用 RAG 链生成回答
        with st.spinner("AI 回答中..."):
            res_stream = st.session_state["rag"].chain.stream(
                {"input": prompt},
                # 传入用户的问题

                config.session_config
                # 传入会话配置（包含 session_id，用于读取/保存历史）
            )
            # .stream() = 流式调用，边生成边返回（打字机效果）
            # 对比 .invoke() = 等全部生成完才返回

            def capture(generator, cache_list):
                """包装生成器，同时缓存输出内容"""
                for chunk in generator:
                    cache_list.append(chunk)
                    # 把每个 chunk 存起来
                    yield chunk
                    # yield = 生成器，每次吐出一个 chunk
            # 为什么需要 capture：
            # 流式输出直接显示在页面上，但内容不会自动保存
            # 用 cache_list 把每个 chunk 收集起来，最后拼成完整的回答存入历史

            ai_placeholder.write_stream(capture(res_stream, ai_res_list))
            # write_stream() 把流式内容逐字显示在气泡里
            # 效果：像打字机一样一个字一个字出现

            response_text = "".join(ai_res_list)
            # 把所有 chunk 拼成完整字符串

    # ---- 第5步：保存 AI 回答到历史 ----
    st.session_state["message"].append({"role": "assistant", "content": response_text})
    # 保存 AI 的回答到消息历史
```

***

## 8️⃣ proxy\_server.py — HTTP 代理服务器

### 为什么要有这个文件？

> 这是一个辅助工具。如果你的 Streamlit 应用跑在 `localhost:8501`，但你想让同一局域网的其他设备访问，可能需要一个代理。这个代理把收到的请求转发给 Streamlit，再把响应转回来。

### 逐行注释

```python
"""
简单的 HTTP 代理服务器，将请求转发到 Streamlit
"""
from http.server import HTTPServer, SimpleHTTPRequestHandler
# Python 标准库，用来搭建 HTTP 服务器
# HTTPServer → HTTP 服务器
# SimpleHTTPRequestHandler → 简单的请求处理器

import urllib.request
# 用来发送 HTTP 请求（转发给 Streamlit 后端）

import threading
import socket

BACKEND = "http://localhost:8501"
# Streamlit 默认运行在 8501 端口


class ProxyHandler(SimpleHTTPRequestHandler):
    """代理请求处理器"""

    def do_GET(self):
        """处理 GET 请求"""
        self.proxy_request()
        # 所有 GET 请求都转发给后端

    def do_POST(self):
        """处理 POST 请求"""
        self.proxy_request()
        # 所有 POST 请求也转发

    def proxy_request(self):
        """转发请求的核心逻辑"""

        # ---- 第1步：构建目标 URL ----
        url = BACKEND + self.path
        # self.path 是请求路径，比如 "/api/data"
        # 拼成完整的后端 URL：http://localhost:8501/api/data

        # ---- 第2步：获取请求体（如果是 POST） ----
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length) if content_length > 0 else None
        # self.rfile 是请求的输入流
        # 读取 content_length 长度的字节

        # ---- 第3步：转发请求 ----
        try:
            req = urllib.request.Request(url, data=body, method=self.command)
            # 创建一个新的请求对象，目标地址是后端

            for header, value in self.headers.items():
                if header.lower() not in ('host', 'connection'):
                    req.add_header(header, value)
            # 复制原始请求的头部（排除 host 和 connection，这两个要重新设置）

            req.add_header('X-Forwarded-For', self.client_address[0])
            # X-Forwarded-For 告诉后端：原始请求来自哪个 IP

            with urllib.request.urlopen(req, timeout=30) as response:
                # 发送请求，等待响应，超时 30 秒

                response_body = response.read()
                response_headers = dict(response.headers)

                self.send_response(response.status)
                # 发送响应状态码（如 200、404 等）

                for header, value in response_headers.items():
                    if header.lower() not in ('transfer-encoding', 'connection'):
                        self.send_header(header, value)
                self.end_headers()
                # 复制后端的响应头部

                self.wfile.write(response_body)
                # 把后端的响应体发给客户端

        except Exception as e:
            self.send_error(502, f"代理错误: {str(e)}")
            # 502 = Bad Gateway，代理服务器转发失败

    def log_message(self, format, *args):
        """减少日志输出（覆盖默认的日志方法，让它什么都不打印）"""
        pass


def get_free_port():
    """获取一个空闲端口"""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(('', 0))
        # 绑定到端口 0 = 让操作系统自动分配一个空闲端口
        return s.getsockname()[1]
        # 返回分配到的端口号


def run_proxy():
    """启动代理服务器"""
    port = get_free_port()
    server = HTTPServer(('0.0.0.0', port), ProxyHandler)
    # '0.0.0.0' 监听所有网卡的请求（局域网可访问）
    print(f"[INFO] 代理服务器启动在端口 {port}")
    print(f"[INFO] 转发到 {BACKEND}")
    server.serve_forever()
    # serve_forever() 一直运行，等待请求


if __name__ == '__main__':
    run_proxy()
```

***

## 🔗 模块之间的关系图

```
用户打开网页
    │
    ├── streamlit run app_upload.py  ← 上传知识
    │       │
    │       └── KnowledgeBaseService
    │               ├── RecursiveCharacterTextSplitter（切分文本）
    │               ├── Chroma + DashScopeEmbeddings（向量化+存库）
    │               └── MD5 去重
    │
    └── streamlit run app_chat.py  ← 问答聊天
            │
            ├── RagService
            │       ├── VectorStoreService → Chroma（检索知识）
            │       ├── ChatPromptTemplate（组装提示词）
            │       ├── ChatTongyi（大模型生成回答）
            │       └── FileChatMessageHistory（保存历史）
            │
            └── Streamlit UI（显示聊天界面）

配置中心：config_data.py（所有参数集中在这里）
代理服务：proxy_server.py（可选，方便局域网访问）
```

***

## 🧠 核心概念速查表（小白版）

| 概念                             | 一句话解释                       | 在项目中的位置                               |
| ------------------------------ | --------------------------- | ------------------------------------- |
| **Streamlit**                  | 用 Python 写网页的库              | app\_chat.py, app\_upload.py          |
| **session\_state**             | Streamlit 的"记忆"，防止页面刷新丢数据   | app\_chat.py, app\_upload.py          |
| **Chroma**                     | 向量数据库，存"文字→数字"的映射           | vector\_stores.py, knowledge\_base.py |
| **Embedding**                  | 把文字变成一串数字，相似文字的数字也接近        | DashScopeEmbeddings                   |
| **Vector Store**               | 存向量的数据库，支持相似度搜索             | vector\_stores.py                     |
| **Retriever**                  | 检索器，从向量库里找最相关的内容            | vector\_stores.py → get\_retriever()  |
| **RAG**                        | 先检索知识，再生成回答                 | rag.py                                |
| **Chain**                      | LangChain 的流水线，把多个步骤串起来     | rag.py → \_\_get\_chain()             |
| **Prompt Template**            | 提示词模板，定义给 AI 看的输入格式         | rag.py → prompt\_template             |
| **ChatTongyi**                 | 通义千问大模型的 LangChain 封装       | rag.py → chat\_model                  |
| **StrOutputParser**            | 把 AI 输出转成字符串                | rag.py → chain                        |
| **RunnablePassthrough**        | 透传，数据原封不动传给下一步              | rag.py → chain                        |
| **RunnableWithMessageHistory** | 自动管理聊天历史的包装器                | rag.py → conversation\_chain          |
| **TextSplitter**               | 把长文本切成短块                    | knowledge\_base.py → spliter          |
| **MD5**                        | 文本的"指纹"，用来判断内容是否重复          | knowledge\_base.py                    |
| **FileChatMessageHistory**     | 把聊天记录存到本地文件                 | file\_history\_store.py               |
| **.env**                       | 存 API Key 等敏感信息的文件，不提交到 Git | 项目根目录                                 |

***

> 📌 **学习建议**：按文件顺序读，先理解每个函数"做什么"，再看"怎么做的"。遇到不懂的库函数，搜"LangChain XXX 中文教程"或"Streamlit XXX 教程"即可。

