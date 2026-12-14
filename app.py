import streamlit as st
import pandas as pd
import plotly.express as px
import os

# ===== 导入核心模块 =====
import utils
import ai_helper

# ===================== 页面基础配置 =====================
st.set_page_config(page_title="个人记账分析工具", layout="wide")

custom_css = """
<style>
    html, body, [class*="css"] { font-family: "Microsoft YaHei", sans-serif; }
    h1, h2, h3, h4 { font-weight: 700 !important; }
    .card-shadow { box-shadow: 0 4px 12px rgba(0,0,0,0.06); }
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

# 顶部渐变标题栏
st.markdown("""
<div style="padding:22px; background: linear-gradient(135deg, #74b9ff, #0984e3); border-radius:16px; color:white;" class="card-shadow">
    <h2 style="margin:0; font-size:28px;"> 个人记账分析工具</h2>
    <p style="margin:8px 0 0; font-size:16px; opacity:0.92;">上传账单表格，自动统计收支，并生成 AI 消费建议</p>
</div>
""", unsafe_allow_html=True)
st.divider()

# ========== 侧边栏区域 ==========
with st.sidebar:
    st.markdown("""
    <div style="padding:14px; background:linear-gradient(135deg,#ffeaa7,#fdcb6e); border-radius:12px; color:#2d3436;">
        <h3 style="margin:0; font-size:18px;"> 账单文件</h3>
    </div>
    """, unsafe_allow_html=True)

    # 上传表格
    uploaded_file = st.file_uploader("上传表格", type=["csv", "xlsx"])
    use_demo = st.checkbox("先用示例数据看一下效果")

    st.divider()

    # 新增：网页输入 API Key
    api_key_input = st.text_input(
        "智谱 API Key",
        type="password",
        placeholder="粘贴你的智谱 API Key",
        help="仅用于本地/本次会话调用大模型，不会上传保存"
    )

    st.markdown("""
    <div style="background:#dfe6e9; padding:12px; border-radius:10px; font-size:14px; color:#2d3436;">
     温馨提示：<br>
     支持 csv / xlsx<br>
     收支类型填写：收入 / 支出
    </div>
    """, unsafe_allow_html=True)

# ========== 数据处理与统计 ==========
df = None

if uploaded_file is not None:
    try:
        if uploaded_file.name.lower().endswith(".csv"):
            try:
                df = pd.read_csv(uploaded_file, encoding="utf-8-sig")
            except UnicodeDecodeError:
                uploaded_file.seek(0)
                df = pd.read_csv(uploaded_file, encoding="gbk")
        else:
            df = pd.read_excel(uploaded_file)
    except Exception:
        st.error("文件读取失败，请检查文件格式。")
elif use_demo:
    try:
        df = pd.read_csv("data/finance.csv", encoding="utf-8")
    except Exception:
        st.error("找不到示例数据文件 data/finance.csv")

if df is not None:
    try:
        # 展示可编辑的账单明细
        st.markdown(
            """<div style="padding:12px; background:#a29bfe; border-radius:12px; color:white;">
            <h4 style="margin:0;"> 账单明细（可直接修改）</h4></div>""",
            unsafe_allow_html=True
        )
        with st.expander("点开查看、编辑每一笔记录", expanded=False):
            df = st.data_editor(df, use_container_width=True)

        st.divider()

        # 调用 utils.py 进行统计（注意缩进已修正）
        result = utils.analyze_finance(df)

        if "error" in result:
            st.error(result["error"])
        else:
            # 三个汇总卡片
            c1, c2, c3 = st.columns(3)

            with c1:
                st.markdown(
                    f"""<div style="background:linear-gradient(135deg,#55efc4,#00b894); padding:24px; border-radius:14px; text-align:center;" class="card-shadow">
                    <div style="font-size:15px; color:#2d3436; font-weight:500;">总收入</div>
                    <div style="font-size:28px; font-weight:bold; color:#00694c;">{result['total_income']:.2f} 元</div>
                    </div>""",
                    unsafe_allow_html=True
                )

            with c2:
                st.markdown(
                    f"""<div style="background:linear-gradient(135deg,#ff7675,#d63031); padding:24px; border-radius:14px; text-align:center;" class="card-shadow">
                    <div style="font-size:15px; color:white; font-weight:500;">总支出</div>
                    <div style="font-size:28px; font-weight:bold; color:white;">{result['total_expense']:.2f} 元</div>
                    </div>""",
                    unsafe_allow_html=True
                )

            with c3:
                rest_color_bg = (
                    "linear-gradient(135deg,#74b9ff,#0984e3)"
                    if result['balance'] >= 0
                    else "linear-gradient(135deg,#fab1a0,#e17055)"
                )
                text_color = "#003b70" if result['balance'] >= 0 else "#8c2d18"

                st.markdown(
                    f"""<div style="background:{rest_color_bg}; padding:24px; border-radius:14px; text-align:center;" class="card-shadow">
                    <div style="font-size:15px; color:white; font-weight:500;">当前结余</div>
                    <div style="font-size:28px; font-weight:bold; color:{text_color};">{result['balance']:.2f} 元</div>
                    </div>""",
                    unsafe_allow_html=True
                )

            st.divider()

            # 图表展示
            st.markdown(
                """<div style="padding:12px; background:#fd79a8; border-radius:12px; color:white;">
                <h4 style="margin:0;">收支图表</h4></div>""",
                unsafe_allow_html=True
            )
            col_a, col_b = st.columns(2)

            with col_a:
                fig_pie = px.pie(
                    values=[result["total_income"], result["total_expense"]],
                    names=["收入", "支出"],
                    title="收入和支出占比",
                    color_discrete_sequence=["#00b894", "#e17055"],
                    hole=0.2
                )
                fig_pie.update_layout(title_x=0.5, font={"size": 14})
                st.plotly_chart(fig_pie, use_container_width=True)

            with col_b:
                if result.get("category_data"):
                    cat_sum = pd.Series(result["category_data"]).sort_values(ascending=False)
                    fig_bar = px.bar(
                        x=cat_sum.values,
                        y=cat_sum.index,
                        orientation="h",
                        title="各类开销排行",
                        labels={"x": "金额（元）", "y": "分类"},
                        color_discrete_sequence=["#0984e3"]
                    )
                    fig_bar.update_layout(
                        yaxis=dict(autorange="reversed"),
                        title_x=0.5,
                        font={"size": 14}
                    )
                    st.plotly_chart(fig_bar, use_container_width=True)
                else:
                    st.info("目前还没有支出记录")

            st.divider()

            # AI 消费建议
            st.markdown(
                """<div style="padding:12px; background:#00b894; border-radius:12px; color:white;">
                <h4 style="margin:0;">AI 消费建议</h4></div>""",
                unsafe_allow_html=True
            )

            style_choice = st.radio("选择 AI 风格", ["毒舌", "耐心温柔"], horizontal=True)

            if st.button("生成消费建议", type="primary"):
                with st.spinner("AI 正在分析你的账单数据..."):
                    advice_text = ai_helper.get_ai_advice(
                        result["feature_text"],
                        style_choice,
                        api_key_input
                    )

                    st.markdown(
                        f"""
                        <div style="background:#fff; padding:22px; border-radius:14px; border:2px solid #74b9ff;" class="card-shadow">
                            {advice_text}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

    except Exception as e:
        st.error("账单处理出错，请检查表头")
        st.caption(f"详情：{e}")

else:
    st.info("请在左侧上传记账表格，或勾选示例账单先看看效果")
