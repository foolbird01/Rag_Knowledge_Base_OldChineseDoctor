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