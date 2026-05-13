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
st.dataframe(data)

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