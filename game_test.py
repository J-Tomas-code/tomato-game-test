import streamlit as st
import random
import time

# ==========================================
# 1. 全局配置与状态初始化
# ==========================================
ITEMS_CONFIG = {
    "子弹(3发)":  {"prob": 0.20, "type": "ammo", "amount": 3},
    "符咒":      {"prob": 0.30, "type": "item"},
    "无敌药水":  {"prob": 0.10, "type": "item"},
    "僵尸夹":    {"prob": 0.10, "type": "item"},
    "糯米":      {"prob": 0.10, "type": "item"},
    "穿墙药水":  {"prob": 0.10, "type": "item"},
    "手枪":      {"prob": 0.10, "type": "equip"}
}

# 初始化 Session State (网页刷新时不丢失数据)
if 'inventory' not in st.session_state:
    st.session_state.inventory = {k: 0 for k in ITEMS_CONFIG if k != "子弹(3发)"}
    st.session_state.inventory["子弹"] = 0

if 'game_state' not in st.session_state:
    st.session_state.game_state = {
        "day": 1,
        "mode": "day",  # day 或 night
        "draw_chances": 0,
        "hand": [],
        "score": 0,
        "msg": "欢迎来到僵尸生存游戏！",
        "logs": []  # 战斗日志
    }

# ==========================================
# 2. 核心逻辑函数
# ==========================================
def get_card_value(rank):
    if rank in ['J', 'Q', 'K']: return 0.5
    if rank == 'A': return 1
    return int(rank)

def draw_card():
    ranks = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K']
    suits = ['♠', '♥', '♣', '♦']
    card = (random.choice(suits), random.choice(ranks))
    st.session_state.game_state['hand'].append(card)
    val = get_card_value(card[1])
    st.session_state.game_state['score'] += val

def reset_round():
    st.session_state.game_state['hand'] = []
    st.session_state.game_state['score'] = 0
    st.session_state.game_state['msg'] = "新的一轮开始了，请点击【要牌】"

def simulate_night_battle():
    # 简单的战报模拟系统
    inv = st.session_state.inventory
    zombies = 3 + st.session_state.game_state['day']
    logs = [f"🌙 第 {st.session_state.game_state['day']} 夜开始，周围有 {zombies} 只僵尸！"]
    
    survived = True
    
    for i in range(zombies):
        logs.append(f"--- 遭遇第 {i+1} 只僵尸 ---")
        
        # 优先用枪
        if inv["手枪"] > 0 and inv["子弹"] > 0:
            inv["子弹"] -= 1
            logs.append(f"🔫 砰！你开枪击毙了它。剩余子弹: {inv['子弹']}")
            continue
            
        # 用符咒
        if inv["符咒"] > 0:
            inv["符咒"] -= 1
            logs.append(f"📜 你甩出一张符咒，僵尸被定住了！")
            continue
            
        # 用糯米
        if inv["糯米"] > 0:
            inv["糯米"] -= 1
            logs.append(f"🍚 撒了一把糯米，僵尸惨叫逃跑。")
            continue
            
        # 啥都没有，肉搏
        logs.append(f"😱 你手无寸铁！被僵尸抓伤了！")
        if random.random() < 0.3: # 30%概率死亡
            survived = False
            logs.append(f"💀 你失血过多，倒下了...")
            break
        else:
            logs.append(f"🩸 幸好只是皮外伤，你逃走了。")
    
    if survived:
        logs.append(f"☀️ 天亮了，你活了下来！")
        st.session_state.game_state['day'] += 1
    else:
        logs.append(f"🔚 游戏结束。")
        # 重置游戏
        st.session_state.game_state['day'] = 1
        st.session_state.inventory = {k: 0 for k in st.session_state.inventory}
    
    st.session_state.game_state['logs'] = logs
    st.session_state.game_state['mode'] = "day" # 回到白天

# ==========================================
# 3. 界面渲染 (UI)
# ==========================================
st.title("🧟 僵尸生存：十点半 PRO")

# 侧边栏：显示背包
st.sidebar.title(f"🎒 背包 (第 {st.session_state.game_state['day']} 天)")
for k, v in st.session_state.inventory.items():
    st.sidebar.write(f"**{k}:** {v}")

# --- 模式一：白天抽卡 ---
if st.session_state.game_state['mode'] == 'day':
    st.header("☀️ 白天：搜集物资")
    st.info("玩法：玩十点半赢取抽奖机会。点数越接近10.5越好，超过爆牌！")
    
    # 状态区
    col1, col2 = st.columns(2)
    with col1:
        st.metric("当前点数", st.session_state.game_state['score'])
    with col2:
        st.metric("剩余抽奖次数", st.session_state.game_state['draw_chances'])
        
    # 显示手牌
    cards_str = " ".join([f"[{c[0]}{c[1]}]" for c in st.session_state.game_state['hand']])
    if cards_str:
        st.write(f"🎴 手牌: {cards_str}")
    
    st.write(f"📢 {st.session_state.game_state['msg']}")
    
    # 游戏操作按钮
    c1, c2, c3 = st.columns(3)
    
    if c1.button("🃏 要牌"):
        draw_card()
        score = st.session_state.game_state['score']
        if score > 10.5:
            st.error(f"💥 爆牌了！({score}点)")
            reset_round()
        elif score == 10.5:
            st.success("🎉 十点半！获得 3 次抽奖机会！")
            st.session_state.game_state['draw_chances'] += 3
            reset_round()
            
    if c2.button("✋ 停牌/结算"):
        score = st.session_state.game_state['score']
        reward = 0
        if score >= 7: reward = 2
        elif score >= 1: reward = 1
        
        st.session_state.game_state['draw_chances'] += reward
        st.session_state.game_state['msg'] = f"结算完成！获得 {reward} 次机会。"
        reset_round()

    # 抽卡按钮
    if c3.button("🎁 抽物资"):
        if st.session_state.game_state['draw_chances'] > 0:
            st.session_state.game_state['draw_chances'] -= 1
            # 简单抽卡逻辑
            item = random.choice(list(ITEMS_CONFIG.keys()))
            
            # 更新背包
            cfg = ITEMS_CONFIG[item]
            if cfg['type'] == 'ammo':
                st.session_state.inventory['子弹'] += 3
            else:
                st.session_state.inventory[item] += 1
                
            st.success(f"获得了：{item}！")
        else:
            st.warning("抽奖次数不足！请先玩牌赢取次数。")

    st.markdown("---")
    if st.button("🌑 进入夜晚 (开始战斗)"):
        st.session_state.game_state['mode'] = 'night'
        simulate_night_battle()
        st.rerun()

# --- 模式二：夜晚战报 ---
else:
    st.header("🌙 夜晚：僵尸围城")
    
    # 显示战报日志
    for log in st.session_state.game_state['logs']:
        st.write(log)
        time.sleep(0.1) # 假装在打字
        
    if st.button("☀️ 天亮了，继续搜集"):
        st.session_state.game_state['mode'] = 'day'
        st.rerun()
