# Streamlit 学习文档

## 📝 什么是 Streamlit？

**Streamlit** 是一个开源的 Python 框架，专为数据科学家和 AI/ML 工程师设计，可以用**几行代码**快速创建和部署数据应用。

**核心特点：**

- 🚀 **极简代码** - 几行代码即可创建交互式 Web 应用
- 🐍 **纯 Python** - 无需前端知识（HTML/CSS/JavaScript）
- ⚡ **实时更新** - 代码修改后自动刷新浏览器
- 📊 **数据可视化** - 原生支持图表、表格、地图等
- 🚀 **一键部署** - 免费部署到 Streamlit Community Cloud

***

## 🚀 快速开始

### 1. 安装 Streamlit

```bash
# 使用 pip 安装
pip install streamlit

# 或者使用 conda
conda install -c conda-forge streamlit
```

### 2. 验证安装

```bash
streamlit hello
```

浏览器会自动打开 Streamlit 的演示页面。

### 3. 创建第一个应用

创建文件 `app.py`：

```python
import streamlit as st

st.title("我的第一个 Streamlit 应用")
st.write("Hello, World!")
```

运行应用：

```bash
streamlit run app.py
```

浏览器访问 `http://localhost:8501` 查看应用。

***

## 🧩 核心概念

### 1. 基本显示组件

```python
import streamlit as st

# 标题和文本
st.title("主标题")
st.header("一级标题")
st.subheader("二级标题")
st.text("固定宽度文本")
st.markdown("**Markdown 格式**文本")
st.latex(r"LaTeX 公式: E=mc^2")

# 消息提示
st.success("成功消息")
st.info("信息消息")
st.warning("警告消息")
st.error("错误消息")

# 异常显示
st.exception(Exception("异常信息"))
```

### 2. 数据展示

```python
import streamlit as st
import pandas as pd
import numpy as np

# 显示数据框
df = pd.DataFrame({
    "姓名": ["张三", "李四", "王五"],
    "年龄": [25, 30, 35],
    "城市": ["北京", "上海", "广州"]
})
st.dataframe(df)  # 交互式表格
st.table(df)       # 静态表格

# 显示指标
st.metric(label="温度", value="25°C", delta="1.5°C")

# 显示 JSON
st.json({"a": 1, "b": 2})
```

### 3. 图表可视化

```python
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# 生成数据
chart_data = pd.DataFrame(
    np.random.randn(20, 3),
    columns=['A', 'B', 'C']
)

# 折线图
st.line_chart(chart_data)

# 面积图
st.area_chart(chart_data)

# 柱状图
st.bar_chart(chart_data)

# Matplotlib 图表
fig, ax = plt.subplots()
ax.plot(chart_data['A'], label='A')
ax.plot(chart_data['B'], label='B')
ax.legend()
st.pyplot(fig)

# Seaborn 图表
fig, ax = plt.subplots()
sns.histplot(data=chart_data, x='A', ax=ax)
st.pyplot(fig)

# 地图
map_data = pd.DataFrame(
    np.random.randn(100, 2) / [50, 50] + [37.76, -122.4],
    columns=['lat', 'lon']
)
st.map(map_data)
```

***

## 🎛️ 交互组件

### 1. 按钮和输入

```python
import streamlit as st

# 按钮
if st.button("点击我"):
    st.write("按钮被点击了！")

# 下载按钮
st.download_button(
    label="下载数据",
    data="Hello, World!",
    file_name="hello.txt",
    mime="text/plain"
)

# 复选框
if st.checkbox("显示文本"):
    st.write("复选框已勾选")

# 单选按钮
option = st.radio(
    "选择你喜欢的水果：",
    ("苹果", "香蕉", "橙子")
)
st.write(f"你选择了：{option}")

# 下拉选择
option = st.selectbox(
    "你最喜欢的编程语言？",
    ("Python", "JavaScript", "Java", "C++")
)
st.write(f"你选择了：{option}")

# 多选
options = st.multiselect(
    "选择你喜欢的语言：",
    ["中文", "英语", "日语", "法语"]
)
st.write(f"你选择了：{options}")

# 滑块
age = st.slider("你的年龄：", 0, 100, 25)
st.write(f"年龄：{age}")

# 数字输入
number = st.number_input("输入一个数字", min_value=0, max_value=100)
st.write(f"你输入了：{number}")

# 文本输入
name = st.text_input("你的名字：")
st.write(f"你好，{name}！")

# 文本区域
text = st.text_area("输入长文本：")
st.write(f"你输入了：{text}")

# 日期输入
date = st.date_input("选择日期：")
st.write(f"你选择了：{date}")

# 时间输入
time = st.time_input("选择时间：")
st.write(f"你选择了：{time}")

# 文件上传
uploaded_file = st.file_uploader("选择一个文件")
if uploaded_file is not None:
    st.write("文件名：", uploaded_file.name)
```

### 2. 颜色选择器和评分

```python
import streamlit as st

# 颜色选择器
color = st.color_picker("选择颜色：", "#00f900")
st.write(f"你选择了：{color}")

# 评分
rating = st.slider("评分（1-5）", 1, 5, 3)
st.write(f"你的评分：{'⭐' * rating}")
```

***

## 📐 布局控制

### 1. 侧边栏

```python
import streamlit as st

# 侧边栏
st.sidebar.title("侧边栏标题")
st.sidebar.write("这是侧边栏内容")

# 在侧边栏添加组件
name = st.sidebar.text_input("你的名字：")
st.sidebar.write(f"你好，{name}！")
```

### 2. 列布局

```python
import streamlit as st

# 创建两列
col1, col2 = st.columns(2)

with col1:
    st.header("第一列")
    st.write("这是第一列的内容")

with col2:
    st.header("第二列")
    st.write("这是第二列的内容")

# 创建三列，指定比例
col1, col2, col3 = st.columns([1, 2, 1])

with col1:
    st.write("宽度 1")
with col2:
    st.write("宽度 2")
with col3:
    st.write("宽度 1")
```

### 3. 标签页

```python
import streamlit as st

tab1, tab2, tab3 = st.tabs(["标签1", "标签2", "标签3"])

with tab1:
    st.write("这是标签1的内容")
    
with tab2:
    st.write("这是标签2的内容")
    
with tab3:
    st.write("这是标签3的内容")
```

### 4. 展开框

```python
import streamlit as st

# 展开框
with st.expander("点击展开"):
    st.write("这是展开后的内容")
    st.image("https://via.placeholder.com/300")

# 多个展开框
for i in range(3):
    with st.expander(f"项目 {i+1}"):
        st.write(f"这是项目 {i+1} 的详细内容")
```

### 5. 容器

```python
import streamlit as st

# 容器
with st.container():
    st.write("这是容器内的内容")
    st.bar_chart({"data": [1, 2, 3, 4, 5]})

# 空容器（用于动态更新）
placeholder = st.empty()
placeholder.text("初始文本")
# 稍后更新
placeholder.text("更新后的文本")
```

***

## 📄 多页面应用

### 创建多页面应用

```
my_app/
├── app.py           # 主页面
└── pages/
    ├── 1_数据分析.py
    ├── 2_模型训练.py
    └── 3_关于.py
```

**主页面** **`app.py`：**

```python
import streamlit as st

st.title("主页面")
st.write("欢迎来到我的应用！")
```

**子页面** **`pages/1_数据分析.py`：**

```python
import streamlit as st

st.title("数据分析")
st.write("这是数据分析页面")
```

**注意：** 页面文件名前的数字（如 `1_`）决定显示顺序。

***

## 💾 状态管理

### 1. Session State

```python
import streamlit as st

# 初始化 session state
if "count" not in st.session_state:
    st.session_state.count = 0

# 显示当前值
st.write(f"当前计数：{st.session_state.count}")

# 增加计数
if st.button("增加"):
    st.session_state.count += 1

# 重置计数
if st.button("重置"):
    st.session_state.count = 0
```

### 2. 回调函数

```python
import streamlit as st

# 定义回调函数
def on_button_click():
    st.session_state.count += 1

if "count" not in st.session_state:
    st.session_state.count = 0

st.write(f"当前计数：{st.session_state.count}")
st.button("点击我", on_click=on_button_click)
```

***

## 🎨 样式和主题

### 1. 设置页面配置

```python
import streamlit as st

st.set_page_config(
    page_title="我的应用",
    page_icon="📊",
    layout="wide",  # "centered" 或 "wide"
    initial_sidebar_state="expanded"  # "auto", "expanded", "collapsed"
)

st.title("自定义页面配置")
```

### 2. 自定义 CSS

```python
import streamlit as st

# 自定义 CSS
st.markdown(
    """
    <style>
    .main {
        background-color: #f0f2f6;
    }
    .stButton>button {
        background-color: #4CAF50;
        color: white;
        border-radius: 10px;
    }
    </style>
    """,
    unsafe_allow_html=True
)

st.title("自定义样式")
st.write("这个应用有自定义的背景色和按钮样式")
```

***

## 🚀 实战示例

### 示例 1：简单的数据可视化应用

```python
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(page_title="数据可视化应用", layout="wide")

st.title("📊 数据可视化应用")

# 侧边栏控制
st.sidebar.header("控制面板")
data_points = st.sidebar.slider("数据点数量", 10, 100, 50)
chart_type = st.sidebar.selectbox("图表类型", ["折线图", "柱状图", "面积图"])

# 生成数据
data = pd.DataFrame({
    "x": range(data_points),
    "y": np.random.randn(data_points).cumsum()
})

# 显示数据
st.subheader("数据预览")
st.dataframe(data.head())

# 绘制图表
st.subheader(f"{chart_type}")
if chart_type == "折线图":
    st.line_chart(data.set_index("x"))
elif chart_type == "柱状图":
    st.bar_chart(data.set_index("x"))
else:
    st.area_chart(data.set_index("x"))

# 使用 Matplotlib 绘制
st.subheader("Matplotlib 图表")
fig, ax = plt.subplots()
ax.plot(data["x"], data["y"], label="数据")
ax.set_xlabel("X 轴")
ax.set_ylabel("Y 轴")
ax.legend()
st.pyplot(fig)
```

### 示例 2：文件上传和分析

```python
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.title("📁 文件上传和分析")

uploaded_file = st.file_uploader("上传 CSV 文件", type="csv")

if uploaded_file is not None:
    # 读取数据
    df = pd.read_csv(uploaded_file)
    
    # 显示基本信息
    st.subheader("数据预览")
    st.write(df.head())
    
    st.subheader("数据信息")
    st.write(f"行数: {df.shape[0]}")
    st.write(f"列数: {df.shape[1]}")
    
    # 显示统计信息
    st.subheader("统计信息")
    st.write(df.describe())
    
    # 选择列进行可视化
    numeric_columns = df.select_dtypes(include=['float64', 'int64']).columns
    selected_column = st.selectbox("选择要可视化的列", numeric_columns)
    
    # 绘制直方图
    st.subheader(f"{selected_column} 的分布")
    fig, ax = plt.subplots()
    ax.hist(df[selected_column], bins=20)
    ax.set_xlabel(selected_column)
    ax.set_ylabel("频率")
    st.pyplot(fig)
```

### 示例 3：机器学习模型演示

```python
import streamlit as st
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
import pandas as pd

st.title("🤖 机器学习模型演示")

# 加载数据
iris = load_iris()
X = iris.data
y = iris.target

# 侧边栏参数
st.sidebar.header("模型参数")
n_estimators = st.sidebar.slider("树的数量", 10, 200, 100)
max_depth = st.sidebar.slider("最大深度", 1, 20, 5)

# 分割数据
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# 训练模型
model = RandomForestClassifier(
    n_estimators=n_estimators,
    max_depth=max_depth,
    random_state=42
)
model.fit(X_train, y_train)

# 预测
y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)

# 显示结果
st.subheader("模型性能")
st.write(f"准确率: {accuracy:.2%}")

st.subheader("数据集信息")
st.write(f"特征数量: {X.shape[1]}")
st.write(f"样本数量: {X.shape[0]}")

# 显示特征重要性
st.subheader("特征重要性")
feature_importance = pd.DataFrame({
    "特征": iris.feature_names,
    "重要性": model.feature_importances_
}).sort_values("重要性", ascending=False)

st.bar_chart(feature_importance.set_index("特征"))
```

***

## 🌐 部署应用

### 1. Streamlit Community Cloud（免费）

**步骤：**

1. 将代码推送到 GitHub 仓库
2. 访问 <https://share.streamlit.io>
3. 使用 GitHub 账号登录
4. 点击 "New app"
5. 选择仓库、分支和主文件路径
6. 点击 "Deploy"

**要求：**

- 代码必须在公开 GitHub 仓库中
- 需要 `requirements.txt` 文件列出依赖

**`requirements.txt`** **示例：**

```
streamlit
pandas
numpy
matplotlib
seaborn
scikit-learn
```

### 2. 本地部署

```bash
# 运行应用
streamlit run app.py

# 指定端口
streamlit run app.py --server.port 8502

# 允许外部访问
streamlit run app.py --server.address 0.0.0.0
```

### 3. 其他部署选项

- **Streamlit in Snowflake** - 企业级解决方案
- **Heroku** - 云平台部署
- **AWS/Azure/GCP** - 云服务器部署
- **Docker** - 容器化部署

***

## 🎯 最佳实践

### 1. 代码组织

```python
# app.py

# 1. 导入库
import streamlit as st
import pandas as pd
import numpy as np

# 2. 页面配置（必须是第一个 st 命令）
st.set_page_config(page_title="我的应用", layout="wide")

# 3. 辅助函数
def load_data():
    return pd.read_csv("data.csv")

def plot_chart(data):
    st.line_chart(data)

# 4. 主函数
def main():
    st.title("我的应用")
    
    data = load_data()
    st.dataframe(data)
    plot_chart(data)

# 5. 运行主函数
if __name__ == "__main__":
    main()
```

### 2. 性能优化

```python
import streamlit as st
import pandas as pd

# 使用缓存加速
@st.cache_data
def load_data(url):
    return pd.read_csv(url)

# 首次加载会缓存
data = load_data("https://example.com/data.csv")

# 后续调用直接使用缓存
data = load_data("https://example.com/data.csv")
```

### 3. 错误处理

```python
import streamlit as st

try:
    # 可能出错的代码
    result = 10 / 0
except Exception as e:
    st.error(f"发生错误: {e}")
    st.stop()  # 停止执行

st.write("这行代码不会执行")
```

### 4. 用户友好性

```python
import streamlit as st

# 添加帮助文档
st.sidebar.markdown(
    """
    ### 使用说明
    1. 上传 CSV 文件
    2. 选择要分析的列
    3. 查看可视化结果
    """
)

# 添加进度条
import time

progress_bar = st.progress(0)
for i in range(100):
    time.sleep(0.01)
    progress_bar.progress(i + 1)

st.success("处理完成！")
```

***

## 📚 常用技巧

### 1. 显示 HTML

```python
import streamlit as st

# 显示 HTML
st.markdown(
    "<h1 style='color: red;'>红色标题</h1>",
    unsafe_allow_html=True
)
```

### 2. 嵌入视频/音频

```python
import streamlit as st

# 显示视频
st.video("https://www.youtube.com/watch?v=xxxxxx")

# 显示音频
st.audio("audio.mp3")
```

### 3. 显示图片

```python
import streamlit as st
from PIL import Image

# 显示本地图片
image = Image.open("image.jpg")
st.image(image, caption="图片说明", use_column_width=True)

# 显示网络图片
st.image("https://via.placeholder.com/300", caption="网络图片")
```

### 4. 表单（批量输入）

```python
import streamlit as st

with st.form("my_form"):
    st.write("用户信息")
    name = st.text_input("姓名")
    age = st.number_input("年龄", min_value=0, max_value=120)
    submitted = st.form_submit_button("提交")
    
    if submitted:
        st.write(f"姓名: {name}, 年龄: {age}")
```

***

## ❓ 常见问题

**Q: 如何隐藏 Streamlit 的默认菜单？**

A: 在代码开头添加：

```python
st.set_page_config(
    menu_items={
        'Get Help': None,
        'Report a bug': None,
        'About': None
    }
)
```

**Q: 如何加快应用加载速度？**

A:

- 使用 `@st.cache_data` 缓存数据加载
- 使用 `@st.cache_resource` 缓存模型加载
- 减少不必要的重复计算

**Q: 如何部署需要私密数据的应用？**

A:

- 使用 Streamlit Secrets 管理密钥
- 在 `.streamlit/secrets.toml` 中配置本地密钥
- 在 Streamlit Cloud 中配置环境变量

**Q: 如何在应用中使用自定义字体？**

A:

```python
import streamlit as st

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Roboto:wght@400;700&display=swap');
    html, body, [class*="css"] {
        font-family: 'Roboto', sans-serif;
    }
    </style>
    """,
    unsafe_allow_html=True
)
```

***

## 🎓 学习路径

### 第 1 步：基础入门（1-2 天）

- [ ] 安装 Streamlit 并运行第一个应用
- [ ] 学习基本显示组件（st.write, st.title 等）
- [ ] 了解交互组件（按钮、输入框等）

### 第 2 步：数据可视化（3-5 天）

- [ ] 学习图表绘制（line\_chart, bar\_chart 等）
- [ ] 集成 Matplotlib/Plotly
- [ ] 创建数据展示应用

### 第 3 步：交互和布局（1 周）

- [ ] 掌握布局控制（columns, tabs, sidebar）
- [ ] 学习状态管理（session\_state）
- [ ] 创建多页面应用

### 第 4 步：高级主题（2 周）

- [ ] 性能优化（缓存）
- [ ] 部署到 Streamlit Cloud
- [ ] 集成机器学习模型
- [ ] 构建完整的端到端应用

***

## 📖 推荐资源

### 官方资源

- **官方文档**: <https://docs.streamlit.io>
- **API 参考**: <https://docs.streamlit.io/library/api-reference>
- **知识库**: <https://docs.streamlit.io/knowledge-base>
- **社区论坛**: <https://discuss.streamlit.io>

### 学习资源

- **官方教程**: <https://docs.streamlit.io/get-started/tutorials>
- **示例库**: <https://streamlit.io/gallery>
- **YouTube 频道**: <https://www.youtube.com/channel/UC3LD42rjj-Owtxsa6PwGU5Q>

### 社区

- **GitHub**: <https://github.com/streamlit>
- **Twitter**: <https://twitter.com/streamlit>
- **LinkedIn**: <https://www.linkedin.com/company/streamlit>

***

## 🎯 实战项目 Ideas

### 初级项目

1. **个人作品集** - 展示你的项目和技能
2. **待办事项应用** - 简单的任务管理
3. **数据计算器** - 统计数据分析工具

### 中级项目

1. **股票数据可视化** - 实时股票数据展示
2. **图像分类器** - 上传图片并分类
3. **聊天机器人** - 简单的对话界面

### 高级项目

1. **机器学习工作台** - 模型训练和评估
2. **数据仪表盘** - 实时数据监控
3. **NLP 文本分析** - 文本处理和情感分析

***

## 📝 总结

Streamlit 是一个强大且易用的工具，适合快速构建数据应用：

✅ **简单易学** - 几行代码即可创建 Web 应用\
✅ **纯 Python** - 无需前端知识\
✅ **实时更新** - 代码修改自动刷新\
✅ **丰富组件** - 内置大量交互组件\
✅ **免费部署** - Streamlit Community Cloud

**下一步行动：**

1. 安装 Streamlit: `pip install streamlit`
2. 运行示例: `streamlit hello`
3. 创建你的第一个应用
4. 部署到 Streamlit Cloud 分享给他人

***

*文档生成时间：2026-05-11*\
*来源：<https://docs.streamlit.io>*
