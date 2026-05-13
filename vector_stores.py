from langchain_chroma import Chroma
# 从 langchain_chroma 包导入 Chroma 类
# Chroma 是一个向量数据库，能存"文本→向量"的映射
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
#测试

if __name__ == '__main__':
    from dotenv import load_dotenv

    load_dotenv()

    from langchain_community.embeddings import DashScopeEmbeddings

    retriever = VectorStoreService(DashScopeEmbeddings(model="text-embedding-v4")).get_retriever()

    res = retriever.invoke("在中医的角度论证训练腹肌是否影响发育")

    print(res)


