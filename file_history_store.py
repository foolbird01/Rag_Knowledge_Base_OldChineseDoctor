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

'''
这是一个历史消息存储，读取，删除的文件
-首先初始化一下要读取的历史记录，通常是聊天文件目录下对应的用户聊天文件
-property这个装饰器来把函数变成一个属性，相当于依赖注入，读取这个属性的时候，会调用属性函数来读取历史消息
-创建添加和删除历史记录的函数

最后封装一个工厂函数，get_history，供给RunnableWithMessageHistory这个类调用




'''