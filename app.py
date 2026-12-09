# -*- coding: utf-8 -*-
"""
大学生消费预警系统 · 前端
技术栈：Streamlit + Pandas + Plotly
运行：streamlit run app.py
"""
import os
import json
import random
from datetime import datetime

import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

# ============ 页面基础配置 ============
st.set_page_config(
    page_title="大学生消费预警系统",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============ 样式（CSS） ============
PRIMARY = "#2E5496"
DANGER = "#C0392B"
WARNING = "#E67E22"
SUCCESS = "#27AE60"

st.markdown(f"""
<style>
    .main .block-container {{ padding-top: 1.5rem; }}
    .stMetric {{ background: #f7f9fc; border-radius: 10px; padding: 12px; }}
    .stMetric label {{ font-size: 0.9rem !important; }}
    .stMetric div[data-testid="stMetricValue"] {{ font-size: 1.8rem !important; color: {PRIMARY}; }}
    .stButton > button {{
        background-color: {PRIMARY}; color: white; border-radius: 8px;
        border: none; padding: 0.4rem 1.2rem; font-weight: 600;
    }}
    .stButton > button:hover {{ background-color: #1F3864; }}
    .big-title {{ font-size: 2rem; font-weight: 700; color: {PRIMARY}; }}
    .sub-title {{ color: #7f8c8d; font-size: 0.95rem; }}
</style>
""", unsafe_allow_html=True)


# ============ 数据层 ============
DATA_FILE = "records.json"

CATEGORIES = ["饮食", "娱乐", "日用", "学习", "交通", "社交", "其他"]
PLATFORMS = ["线下", "淘宝", "抖音直播", "拼多多", "京东", "外卖", "其他"]
MOODS = ["普通", "开心", "焦虑", "生气", "无聊"]


def load_records():
    """从本地文件加载记录"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def save_records(records):
    """保存记录到本地文件"""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)


def init_state():
    if "records" not in st.session_state:
        st.session_state.records = load_records()


# ============ 预警算法（本地占位，后续替换为队友B的真实算法）============
def check_warning(records):
    """
    输入：消费记录列表
    输出：预警结果字典
    【接口约定】这个函数由前端调用，后续接入队友B的真实算法
    """
    if not records:
        return None

    df = pd.DataFrame(records)
    total = float(df["金额"].sum())
    n = len(df)

    # 月预算默认 2000，可扩展为用户自定义
    budget = 2000.0

    # ---- 三维判定 ----
    # 1. 内容异常：娱乐+社交占比过高
    content_ratio = (df[df["类别"].isin(["娱乐", "社交"])]["金额"].sum() / total) if total else 0
    # 2. 形式异常：线上小额高频（单笔<20且笔数多）
    small = df[df["金额"] < 20]
    form_ratio = len(small) / n if n else 0
    # 3. 初衷冲动：深夜(22点后)+直播平台
    impulse = df[(df["时间"] >= 22) & (df["平台"] == "抖音直播")]
    impulse_ratio = len(impulse) / n if n else 0

    score = 0
    reasons = []
    if content_ratio > 0.4:
        score += 1
        reasons.append(f"娱乐/社交占比 {content_ratio:.0%}，享乐型消费偏高")
    if form_ratio > 0.5:
        score += 1
        reasons.append(f"{len(small)} 笔为 20 元以下小额，碎片化支出明显")
    if impulse_ratio > 0.2:
        score += 2
        reasons.append(f"{len(impulse)} 笔为深夜直播消费，冲动倾向明显")

    # ---- 超支预测（简单线性外推）----
    days = max(set(df["日期"].apply(lambda x: x.split("-")[2]) if "日期" in df.columns else ["01"]))
    predicted = total * 30 / max(int(max(days)) if days else 1, 1)

    if total > budget or score >= 3:
        level = "红色"
        over = True
    elif total > budget * 0.7 or score >= 1:
        level = "黄色"
        over = False
    else:
        level = "绿色"
        over = False

    return {
        "等级": level,
        "是否超支": over,
        "已花": total,
        "预算": budget,
        "月底预测": round(predicted, 1),
        "原因": "；".join(reasons) if reasons else "消费结构健康",
        "内容风险": content_ratio,
        "形式风险": form_ratio,
        "冲动风险": impulse_ratio,
    }


# ============ 页面：侧边栏 ============
init_state()

st.sidebar.markdown('<p class="big-title">💰 消费预警</p>', unsafe_allow_html=True)
st.sidebar.markdown('<p class="sub-title">大学生三维消费预警系统</p>', unsafe_allow_html=True)
st.sidebar.divider()

page = st.sidebar.radio("导航", ["📝 记账", "⚠️ 预警中心", "📊 消费分析", "📄 月度报告"], label_visibility="collapsed")

st.sidebar.divider()
st.sidebar.metric("累计记录", f"{len(st.session_state.records)} 笔")
total_all = sum(r["金额"] for r in st.session_state.records)
st.sidebar.metric("累计支出", f"{total_all:.0f} 元")


# ============ 页面一：记账 ============
if page.startswith("📝"):
    st.title("📝 记账")
    st.caption("记录每一笔消费，系统会自动分析你的消费习惯")

    col1, col2 = st.columns([2, 1])
    with col1:
        with st.form("add_form", clear_on_submit=True):
            amount = st.number_input("消费金额（元）", min_value=0.0, step=1.0, value=0.0)
            c1, c2 = st.columns(2)
            with c1:
                category = st.selectbox("消费类别", CATEGORIES)
            with c2:
                platform = st.selectbox("消费平台", PLATFORMS)
            c3, c4 = st.columns(2)
            with c3:
                hour = st.slider("消费时间（时）", 0, 23, 12)
            with c4:
                mood = st.selectbox("当时心情", MOODS)
            note = st.text_input("备注（选填）", placeholder="比如：双11抢购、请同学吃饭…")

            submitted = st.form_submit_button("➕ 记录这笔消费", use_container_width=True)

            if submitted:
                if amount <= 0:
                    st.warning("金额要大于 0 哦")
                else:
                    new = {
                        "日期": datetime.now().strftime("%Y-%m-%d"),
                        "时间": hour,
                        "金额": float(amount),
                        "类别": category,
                        "平台": platform,
                        "心情": mood,
                        "备注": note,
                    }
                    st.session_state.records.append(new)
                    save_records(st.session_state.records)
                    st.success(f"✅ 已记录：{category} {amount:.0f} 元（{platform}）")
                    st.rerun()

    with col2:
        st.subheader("快速模板")
        for label, tpl in [
            ("☕ 一杯奶茶", {"金额": 15.0, "类别": "饮食", "平台": "外卖", "时间": 15}),
            ("🛒 直播秒杀", {"金额": 99.0, "类别": "娱乐", "平台": "抖音直播", "时间": 23}),
            ("📚 学习资料", {"金额": 50.0, "类别": "学习", "平台": "淘宝", "时间": 10}),
            ("🍚 食堂三餐", {"金额": 35.0, "类别": "饮食", "平台": "线下", "时间": 12}),
        ]:
            if st.button(label, use_container_width=True, key=tpl["平台"]+tpl["类别"]):
                new = {
                    "日期": datetime.now().strftime("%Y-%m-%d"),
                    "时间": tpl["时间"],
                    "金额": tpl["金额"],
                    "类别": tpl["类别"],
                    "平台": tpl["平台"],
                    "心情": "普通",
                    "备注": "",
                }
                st.session_state.records.append(new)
                save_records(st.session_state.records)
                st.rerun()

    st.divider()
    st.subheader(f"历史记录（共 {len(st.session_state.records)} 笔）")
    if st.session_state.records:
        df = pd.DataFrame(st.session_state.records)
        st.dataframe(
            df.sort_values(by=["日期"], ascending=False)[["日期", "时间", "金额", "类别", "平台", "心情", "备注"]],
            use_container_width=True, hide_index=True,
        )
        if st.button("🗑️ 清空全部记录", type="secondary"):
            st.session_state.records = []
            save_records([])
            st.rerun()
    else:
        st.info("还没有记录，开始你的第一笔记账吧 ✍️")


# ============ 页面二：预警中心 ============
elif page.startswith("⚠️"):
    st.title("⚠️ 预警中心")
    st.caption("基于三维消费画像，实时评估你的消费健康度")

    result = check_warning(st.session_state.records)

    if result is None:
        st.info("还没有消费记录，先去记账几笔吧~")
    else:
        # 顶部状态卡
        if result["等级"] == "红色":
            st.error(f"🔴 **红色预警** — {result['原因']}")
        elif result["等级"] == "黄色":
            st.warning(f"🟡 **黄色预警** — {result['原因']}")
        else:
            st.success("🟢 **消费健康** — 当前消费结构合理")

        # 核心指标
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("本月已花", f"{result['已花']:.0f} 元", f"预算 {result['预算']:.0f}")
        c2.metric("月底预测", f"{result['月底预测']:.0f} 元",
                  "超支" if result["月底预测"] > result["预算"] else "安全")
        c3.metric("内容风险", f"{result['内容风险']:.0%}", "偏高" if result["内容风险"] > 0.4 else "正常")
        c4.metric("冲动风险", f"{result['冲动风险']:.0%}", "偏高" if result["冲动风险"] > 0.2 else "正常")

        st.divider()

        # 三维雷达图
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("三维风险画像")
            dims = pd.DataFrame({
                "维度": ["内容风险", "形式风险", "冲动风险"],
                "占比": [result["内容风险"], result["形式风险"], result["冲动风险"]],
            })
            fig = px.bar(dims, x="维度", y="占比", color="占比",
                         color_continuous_scale=["#27AE60", "#E67E22", "#C0392B"],
                         range_y=[0, 1])
            fig.update_layout(height=300, showlegend=False, margin=dict(l=20, r=20, t=20, b=20))
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.subheader("消费内容分布")
            df = pd.DataFrame(st.session_state.records)
            cat = df.groupby("类别")["金额"].sum().reset_index()
            fig2 = px.pie(cat, names="类别", values="金额", hole=0.4)
            fig2.update_layout(height=300, margin=dict(l=20, r=20, t=20, b=20))
            st.plotly_chart(fig2, use_container_width=True)

        st.divider()
        st.subheader("近期冲动型消费明细")
        df = pd.DataFrame(st.session_state.records)
        flag = df[(df["时间"] >= 22) | (df["金额"] < 20) | (df["平台"] == "抖音直播")]
        if len(flag):
            st.dataframe(flag.sort_values("时间", ascending=False)[["日期", "时间", "金额", "类别", "平台"]],
                         use_container_width=True, hide_index=True)
        else:
            st.success("暂无冲动消费记录，继续保持 👍")


# ============ 页面三：消费分析 ============
elif page.startswith("📊"):
    st.title("📊 消费分析")
    st.caption("多维度洞察你的消费结构")

    if not st.session_state.records:
        st.info("还没有记录，先去记账吧~")
    else:
        df = pd.DataFrame(st.session_state.records)

        tab1, tab2, tab3 = st.tabs(["类别分析", "平台分析", "时间分析"])

        with tab1:
            col1, col2 = st.columns(2)
            with col1:
                cat = df.groupby("类别")["金额"].sum().sort_values(ascending=False).reset_index()
                fig = px.bar(cat, x="类别", y="金额", color="金额",
                             color_continuous_scale=["#3498DB", "#2E5496"])
                fig.update_layout(height=350, showlegend=False)
                st.plotly_chart(fig, use_container_width=True)
            with col2:
                fig2 = px.pie(df.groupby("类别")["金额"].sum().reset_index(),
                              names="类别", values="金额", hole=0.4)
                fig2.update_layout(height=350)
                st.plotly_chart(fig2, use_container_width=True)

        with tab2:
            plat = df.groupby("平台")["金额"].sum().sort_values(ascending=False).reset_index()
            fig = px.bar(plat, x="平台", y="金额", color="平台")
            fig.update_layout(height=350, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
            st.caption("线上化程度越高、平台越分散，越容易产生无感消费")

        with tab3:
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("**各时段消费热力**")
                time_amt = df.groupby("时间")["金额"].sum().reset_index()
                fig = px.line(time_amt, x="时间", y="金额", markers=True)
                fig.update_layout(height=300)
                st.plotly_chart(fig, use_container_width=True)
            with col2:
                st.markdown("**小额高频消费**")
                bins = pd.cut(df["金额"], bins=[0, 20, 50, 100, 10000],
                              labels=["≤20", "21-50", "51-100", ">100"])
                small = bins.value_counts().sort_index().reset_index()
                small.columns = ["金额区间", "笔数"]
                fig = px.bar(small, x="金额区间", y="笔数", color="笔数")
                fig.update_layout(height=300, showlegend=False)
                st.plotly_chart(fig, use_container_width=True)
            st.info("20 元以下的碎片支出最容易不知不觉花掉，是本系统重点监控对象")


# ============ 页面四：月度报告 ============
elif page.startswith("📄"):
    st.title("📄 月度消费报告")
    st.caption(f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}")

    result = check_warning(st.session_state.records)

    if result is None:
        st.info("还没有记录，先去记账吧~")
    else:
        df = pd.DataFrame(st.session_state.records)

        # 总览
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("总支出", f"{result['已花']:.0f} 元")
        c2.metric("总笔数", f"{len(df)} 笔")
        c3.metric("笔均消费", f"{result['已花']/len(df):.1f} 元")
        c4.metric("主要类别", df.groupby("类别")["金额"].sum().idxmax())

        st.divider()

        # 消费性格
        st.subheader("🧑‍🎓 你的消费性格画像")
        if result["冲动风险"] > 0.2:
            st.warning("**冲动型消费者**：容易被深夜、直播、秒杀等场景触发购买，注意情绪化消费")
        elif result["内容风险"] > 0.4:
            st.warning("**享乐型消费者**：娱乐社交支出占比较高，建议增加学习发展型消费")
        else:
            st.success("**规划型消费者**：消费结构健康，继续保持理性消费习惯")

        # 明细表
        st.subheader("📋 完整消费明细")
        st.dataframe(df.sort_values(["日期", "时间"], ascending=False),
                     use_container_width=True, hide_index=True)

        # 导出
        csv = df.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
        st.download_button(
            label="📥 导出为 CSV",
            data=csv,
            file_name=f"消费记录_{datetime.now().strftime('%Y%m')}.csv",
            mime="text/csv",
        )
