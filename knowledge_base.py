"""
知识库
"""
import os
from dotenv import load_dotenv

# 加载 .env 文件中的环境变量
load_dotenv()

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

'''
这个文件主要做三个功能：文档入库，查询文档，删除文档
'''

# ============================================================
# MD5 去重辅助函数 防止文档重复入库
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
# 知识库服务类 包括上传，获取上传后的列表，列表删除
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


'''
KnowledgeBaseService搭建流程：
1.初始化向量库连接实例，本地存储文件夹，递归分割器
2.创建数据库操作函数
-->传入的字符哈希对比已有哈希数据
-->文本分割上传(判断文本长度切块，并为每个块创建元数据并且存入向量库，同时md5文件添加指纹，防止重复上传)
-->获取文件名列表，通过set去重source，返回filename列表回传前端显示
-->删除文件，获取metadata的数据，比对要删除的filename,比对成功则记录对应的下下标然后索引ids,删除的时候传入ids列表即可删除文件


'''
if __name__ == '__main__':
    #测试一下上传功能
    services=KnowledgeBaseService()
    result=services.upload_by_str('腹肌是否影响发育，中医有话说','testfile')
    print(result)
    # print(services.list_files())

    # result=services.delete_file('testfile')
    # print(result)