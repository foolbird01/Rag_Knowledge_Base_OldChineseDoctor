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
                    print(f"Chunk {i}: {repr(chunk)}")  # 查看每个 chunk

                    cache_list.append(chunk)
                    # 把每个 chunk 存起来
                    yield chunk
                    # yield = 生成器，每次吐出一个 chunk
                    # st.rerun()  # 强制刷新界面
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