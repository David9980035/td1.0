import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="半自动股票决策系统（默认参考值）",
    layout="centered"
)

st.title("📈 半自动股票决策系统（默认参考值）")
st.caption("输入股票代码 → 系统提供默认参考值 → 调整今日数据 → 获取操作建议")

# -------------------
# 股票代码输入
# -------------------
stocks_input = st.text_input(
    "输入股票代码（多个用逗号分隔，例如600519,000002）",
    value="600519"
)
stock_codes = [s.strip() for s in stocks_input.split(",") if s.strip()]
if not stock_codes:
    st.warning("请输入至少一个股票代码")
    st.stop()

# -------------------
# 模拟默认参考值（可以用 CSV/数据库替换）
# -------------------
# 示例字典：股票代码 -> 最近收盘价、成交额、均线
default_data = {
    "600519": {"close": 2000, "ma5": 1980, "ma20": 1950, "ma60": 1900, "amount": 15},
    "000002": {"close": 30, "ma5": 29.5, "ma20": 28, "ma60": 26, "amount": 5},
}

# -------------------
# 多股票 Tabs
# -------------------
tabs = st.tabs(stock_codes)

for idx, code in enumerate(stock_codes):
    with tabs[idx]:
        st.subheader(f"股票代码：{code}")

        # -------------------
        # 获取默认参考值
        # -------------------
        defaults = default_data.get(code, {"close": 10, "ma5": 10, "ma20": 10, "ma60": 10, "amount": 1})
        default_close = defaults["close"]
        default_ma5 = defaults["ma5"]
        default_ma20 = defaults["ma20"]
        default_ma60 = defaults["ma60"]
        default_amount = defaults["amount"]

        # -------------------
        # 半自动输入（带默认值）
        # -------------------
        price = st.number_input("当前收盘价", value=default_close, key=f"{code}_price")
        ma5 = st.number_input("MA5", value=default_ma5, key=f"{code}_ma5")
        ma20 = st.number_input("MA20", value=default_ma20, key=f"{code}_ma20")
        ma60 = st.number_input("MA60", value=default_ma60, key=f"{code}_ma60")
        amount = st.number_input("成交额（亿）", value=default_amount, key=f"{code}_amount")

        st.subheader("多日调整参数")
        adjust_days = st.slider("已调整天数", 0, 20, 0, key=f"{code}_days")
        adjust_low = st.number_input("调整区最低价", value=price*0.95, key=f"{code}_low")
        adjust_max_amount = st.number_input("调整期最大成交额（亿）", value=amount, key=f"{code}_max")
        upper_shadow = st.selectbox("当日是否出现明显上影线", ["否", "是"], key=f"{code}_shadow")
        upper_shadow_flag = True if upper_shadow == "是" else False

        # -------------------
        # 核心函数
        # -------------------
        def is_multi_day_adjustment(days, adjust_low, start_low, adjust_max, start_amount):
            if days < 5:
                return False, "调整时间不足（<5天）"
            if adjust_low < start_low:
                return False, "跌破启动日低点，结构破坏"
            if adjust_max >= start_amount:
                return False, "调整期出现放量，疑似派发"
            return True, "多日调整成立（时间换空间）"

        # -------------------
        # 状态机判断
        # -------------------
        state = "下跌趋势"
        action = "观望"
        position = "0%"
        reason = ""

        # 启动型放量
        if price > ma20 and price > ma60 and amount >= 1.8 * amount:
            state = "中期反转启动"
            action = "试探建仓"
            position = "20%~30%"
            reason = "放量突破关键均线，趋势开始翻多"

        # 多日调整
        ok_adjust, adjust_reason = is_multi_day_adjustment(
            adjust_days, adjust_low, price, adjust_max_amount, amount
        )
        if ok_adjust:
            state = "多日调整确认"
            action = "等待再次放量"
            position = "已有仓位保持"
            reason = adjust_reason

        # 多日调整后再次放量
        if ok_adjust and amount >= 1.5*amount and price > ma20:
            state = "主升趋势成立"
            action = "补仓"
            position = "30%~50%"
            reason = "多日调整后再次放量，趋势确认"

        # 高位放量兑现
        if price > ma20 and amount >= 2.2*amount and upper_shadow_flag:
            state = "高位放量兑现"
            action = "大幅减仓"
            position = "减至 30%~40%"
            reason = "高位放量 + 上影线，情绪兑现区"

        # -------------------
        # 输出
        # -------------------
        st.divider()
        st.subheader("🧭 系统决策结果")
        st.markdown(f"**状态:** {state}")
        st.markdown(f"**建议操作:** {action}")
        st.markdown(f"**参考仓位:** {position}")
        st.markdown(f"**判断依据:** {reason}")
        st.divider()
        st.caption("⚠️ 本系统为决策辅助，不构成投资建议")