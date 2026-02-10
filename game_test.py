import streamlit as st
import random

# 1. 设置网页标题
st.title("🍅 番茄小说配套系统 - 测试版")

# 2. 显示一段欢迎语
st.write("这是主角的专属抽卡系统，目前版本：v0.1")

# 3. 创建一个按钮
if st.button('🔮 开启一次十连抽'):
    # 当按钮被点击时执行的代码
    st.write("---") # 分割线
    st.write("正在沟通天地灵气...")
    
    # 模拟抽卡逻辑
    items = []
    for i in range(10):
        roll = random.randint(1, 100)
        if roll > 95:
            items.append("🔥 **【SSR】太古神王体**")
        elif roll > 80:
            items.append("✨ 【SR】九转金丹")
        else:
            items.append("🌿 【R】路边杂草")
            
    # 显示结果
    for item in items:
        st.write(item)
    st.write("---")
    st.success("十连抽结束！")

# 4. 侧边栏（可以放作者的话）
st.sidebar.title("关于")
st.sidebar.info("这是一个测试网页，用于验证手机端能否运行。")