import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

# --- 核心逻辑：三段式概率模型 ---
def get_current_prob(pity):
    if pity <= 65: return 0.008
    elif 66 <= pity <= 70: return 0.008 + (pity - 65) * 0.04
    elif 71 <= pity <= 75: return 0.208 + (pity - 70) * 0.08
    elif 76 <= pity <= 78: return 0.608 + (pity - 75) * 0.10
    else: return 1.0

def simulate_pulls(target_chars, target_weapons, pity_c, pity_w, guaranteed):
    total = 0
    c_count, w_count = 0, 0
    cur_pity_c, cur_pity_w, cur_guaranteed = pity_c, pity_w, guaranteed
    
    while c_count < target_chars:
        total += 1
        cur_pity_c += 1
        if np.random.random() < get_current_prob(cur_pity_c):
            if cur_guaranteed or np.random.random() < 0.5:
                c_count += 1
                cur_guaranteed = False
            else:
                cur_guaranteed = True
            cur_pity_c = 0
            
    while w_count < target_weapons:
        total += 1
        cur_pity_w += 1
        if np.random.random() < get_current_prob(cur_pity_w):
            w_count += 1
            cur_pity_w = 0
    return total

# --- UI 界面设计 ---
st.set_page_config(page_title="鸣潮抽卡规划器", layout="wide")
st.title("🌊 鸣潮抽卡大数据模拟器")
st.caption("基于 3-Stage 概率上升模型（66抽起飞，79抽保底）")

# 侧边栏：参数输入
with st.sidebar:
    st.header("📌 初始参数")
    target_c = st.number_input("目标 UP 角色数", min_value=0, value=1)
    target_w = st.number_input("目标 专武 数", min_value=0, value=0)
    
    st.divider()
    
    pity_c = st.slider("角色池已垫抽数", 0, 79, 0)
    is_guaranteed = st.checkbox("角色池当前是大保底？")
    pity_w = st.slider("武器池已垫抽数", 0, 79, 0)
    
    st.divider()
    
    iters = st.select_slider("模拟次数 (次数越多越准)", options=[1000, 10000, 50000, 100000], value=10000)
    run_btn = st.button("开始模拟", type="primary", use_container_width=True)

# 主界面：结果展示
if run_btn:
    with st.spinner("正在穿越时空进行千万次抽卡..."):
        results = [simulate_pulls(target_c, target_w, pity_c, pity_w, is_guaranteed) for _ in range(iters)]
        results.sort()
        results = np.array(results)
        
        # 统计数据
        mean_val = np.mean(results)
        p50 = np.percentile(results, 50)
        p90 = np.percentile(results, 90)
        
        # 布局
        col1, col2, col3 = st.columns(3)
        col1.metric("平均预期", f"{mean_val:.1f} 抽")
        col2.metric("50% 欧气线", f"{p50:.0f} 抽")
        col3.metric("90% 稳拿线", f"{p90:.0f} 抽")
        
        # 绘图
        fig, ax = plt.subplots(figsize=(10, 5))
        y = np.arange(1, iters + 1) / iters
        ax.plot(results, y, color='#00FFCC', linewidth=2, label="Wuthering Waves Pulls Simulation CDF")
        ax.fill_between(results, y, color='#00FFCC', alpha=0.2)
        
        # 辅助线
        ax.axhline(0.9, color='orange', linestyle='--', alpha=0.5)
        ax.text(results[0], 0.92, " 90%", color='orange')
        
        ax.set_xlabel("Total Pulls Required")
        ax.set_ylabel("Success Rate (Cumulative)")
        ax.grid(axis='both', alpha=0.3)
        st.pyplot(fig)
        
        st.success(f"模拟完成！如果你有 **{results[int(iters*0.9)]}** 抽，你有 90% 的把握带走心仪的目标。")
else:
    st.info("👈 在左侧设置你的目标和当前进度，点击“开始模拟”查看结果。")