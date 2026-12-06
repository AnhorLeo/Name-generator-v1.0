# -*- coding: utf-8 -*-
import streamlit as st
import streamlit.components.v1 as components
import json
from pypinyin import lazy_pinyin, Style
from llm import call_llm
from fallback import pick_fallback
from prompts import SYSTEM_PROMPT

# 网页基本设置
st.set_page_config(page_title="夜航引路人", page_icon="🌙", layout="centered")

# ================= 1. 边缘克制动态装饰 =================
edge_decor_css = """
<style>
    .corner-decor { position: fixed; width: 30px; height: 30px; border: 2px solid rgba(150, 150, 200, 0.2); pointer-events: none; z-index: 99; animation: breathe 4s ease-in-out infinite alternate; }
    .c-tl { top: 20px; left: 20px; border-right: none; border-bottom: none; border-radius: 5px 0 0 0; }
    .c-tr { top: 20px; right: 20px; border-left: none; border-bottom: none; border-radius: 0 5px 0 0; }
    .c-bl { bottom: 20px; left: 20px; border-right: none; border-top: none; border-radius: 0 0 0 5px; }
    .c-br { bottom: 20px; right: 20px; border-left: none; border-top: none; border-radius: 0 0 5px 0; }
    @keyframes breathe { 0% { border-color: rgba(150, 150, 200, 0.1); box-shadow: 0 0 0 rgba(150,150,200,0); } 100% { border-color: rgba(150, 150, 200, 0.6); box-shadow: 0 0 10px rgba(150,150,200,0.3); } }
    .float-star { position: fixed; background: #fff; border-radius: 50%; pointer-events: none; z-index: 99; opacity: 0; animation: floatUp linear infinite; }
    .fs-1 { width: 3px; height: 3px; left: 15%; bottom: -10px; box-shadow: 0 0 8px 2px rgba(150,150,255,0.8); animation-duration: 12s; animation-delay: 0s; }
    .fs-2 { width: 2px; height: 2px; left: 85%; bottom: -10px; box-shadow: 0 0 8px 2px rgba(255,240,150,0.8); animation-duration: 18s; animation-delay: 2s; }
    .fs-3 { width: 4px; height: 4px; left: 50%; bottom: -10px; box-shadow: 0 0 10px 3px rgba(150,150,255,0.6); animation-duration: 15s; animation-delay: 5s; }
    .fs-4 { width: 2px; height: 2px; left: 70%; bottom: -10px; box-shadow: 0 0 8px 2px rgba(255,255,255,0.8); animation-duration: 20s; animation-delay: 8s; }
    @keyframes floatUp { 0% { transform: translateY(0) scale(0.5); opacity: 0; } 20% { opacity: 0.6; } 80% { opacity: 0.6; } 100% { transform: translateY(-110vh) scale(1.2); opacity: 0; } }
</style>
<div class="corner-decor c-tl"></div><div class="corner-decor c-tr"></div><div class="corner-decor c-bl"></div><div class="corner-decor c-br"></div>
<div class="float-star fs-1"></div><div class="float-star fs-2"></div><div class="float-star fs-3"></div><div class="float-star fs-4"></div>
"""
st.markdown(edge_decor_css, unsafe_allow_html=True)

# ================= 2. 交互式赛博 Logo =================
interactive_logo_html = """
<div id="logo-wrapper" style="display: flex; flex-direction: column; justify-content: center; align-items: center; height: 200px; position: relative; overflow: hidden; padding-top: 10px;">
    <style>
        .logo-svg { transition: transform 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275); cursor: pointer; z-index: 10; }
        .logo-svg:hover { transform: scale(1.1); }
        @keyframes float { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-4px); } }
        @keyframes flicker { 0%, 100% { opacity: 0.8; transform: scale(1); } 50% { opacity: 1; transform: scale(1.15); } }
        @keyframes twinkle { 0%, 100% { opacity: 0.8; } 50% { opacity: 0.1; } }
        .moon { animation: float 3s ease-in-out infinite; }
        .fire { animation: flicker 1s ease-in-out infinite; transform-origin: 50px 57px; }
        .star1 { animation: twinkle 1.5s ease-in-out infinite; }
        .star2 { animation: twinkle 2s ease-in-out infinite 0.5s; }
        .star3 { animation: twinkle 2.5s ease-in-out infinite 1s; }
        .mist-cloud { position: absolute; background: radial-gradient(circle at center, rgba(200, 200, 240, 0.45) 0%, rgba(150, 150, 200, 0) 70%); filter: blur(12px); opacity: 0; z-index: 15; pointer-events: none; }
        @keyframes mist-rise-left { 0% { transform: translateY(60px) translateX(0px) scale(0.6); opacity: 0; } 30% { transform: translateY(-10px) translateX(-5px) scale(1); opacity: 0.8; } 70% { transform: translateY(-30px) translateX(-15px) scale(1.1); opacity: 0.7; } 100% { transform: translateY(-50px) translateX(-30px) scale(1.3); opacity: 0; } }
        @keyframes mist-rise-right { 0% { transform: translateY(60px) translateX(0px) scale(0.6); opacity: 0; } 30% { transform: translateY(-10px) translateX(5px) scale(1); opacity: 0.8; } 70% { transform: translateY(-30px) translateX(15px) scale(1.1); opacity: 0.7; } 100% { transform: translateY(-50px) translateX(30px) scale(1.3); opacity: 0; } }
        .secret-text { position: absolute; top: 50%; transform: translateY(-50%); color: #FFFFFF; font-size: 18px; font-weight: bold; font-family: sans-serif; letter-spacing: 4px; opacity: 0; pointer-events: none; z-index: 20; text-shadow: 0 0 10px rgba(0,0,0,0.9), 0 0 20px rgba(150,150,255,0.9); width: 100%; text-align: center; }
        @keyframes text-fade { 0%, 30% { opacity: 0; transform: translateY(-45%) scale(0.95); } 50%, 75% { opacity: 1; transform: translateY(-50%) scale(1); } 100% { opacity: 0; transform: translateY(-55%) scale(1.05); } }
    </style>
    <div id="logo-click-area">
        <svg class="logo-svg" width="110" height="110" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
            <defs><filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.5" result="blur" /><feMerge><feMergeNode in="blur" /><feMergeNode in="SourceGraphic" /></feMerge></filter></defs>
            <circle cx="50" cy="50" r="45" fill="#1A1C29" stroke="#3A3D5C" stroke-width="1.5"/>
            <path class="moon" d="M 45 25 A 25 25 0 1 1 25 60 A 20 20 0 1 0 45 25 Z" fill="#F6C042" opacity="0.9"/>
            <line x1="50" y1="55" x2="65" y2="75" stroke="#E0D7C6" stroke-width="2" stroke-linecap="round"/>
            <path class="fire" d="M 48 52 Q 50 45 52 52 Q 53 55 50 57 Q 47 55 48 52 Z" fill="#FF5E5B" filter="url(#glow)"/>
            <circle class="star1" cx="75" cy="30" r="1.5" fill="#FFFFFF"/><circle class="star2" cx="65" cy="20" r="1" fill="#FFFFFF"/><circle class="star3" cx="30" cy="75" r="1" fill="#FFFFFF"/>
        </svg>
    </div>
    <div id="secret" class="secret-text">名字藏在雾里</div>
</div>
<script>
    const clickArea = document.getElementById('logo-click-area');
    const wrapper = document.getElementById('logo-wrapper');
    const secretText = document.getElementById('secret');
    const phrases = ["名字藏在雾里", "引路人收到信号", "风吹来了一个名字", "火光闪烁，灵感将至","接下来怎么说···"];
    let isAnimating = false;
    clickArea.addEventListener('click', function(e) {
        if (isAnimating) return;
        isAnimating = true;
        secretText.innerText = phrases[Math.floor(Math.random() * phrases.length)];
        secretText.style.animation = 'none';
        void secretText.offsetWidth;
        secretText.style.animation = 'text-fade 3.5s ease-in-out forwards';
        for(let i=0; i<16; i++) { 
            let cloud = document.createElement('div');
            cloud.className = 'mist-cloud';
            let size = Math.random() * 90 + 50; 
            cloud.style.width = size + 'px';
            cloud.style.height = (size * (Math.random() * 0.4 + 0.6)) + 'px'; 
            let br1 = Math.random() * 50 + 20, br2 = Math.random() * 50 + 20, br3 = Math.random() * 50 + 20, br4 = Math.random() * 50 + 20;
            cloud.style.borderRadius = `${br1}% ${br2}% ${br3}% ${br4}%`;
            let isLeft = Math.random() > 0.5;
            cloud.style.left = (isLeft ? (Math.random() * 30 + 5) : (Math.random() * 30 + 65)) + '%';
            cloud.style.bottom = (Math.random() * 20 - 20) + 'px'; 
            let delay = Math.random() * 1.0;
            cloud.style.animationDelay = delay + 's';
            let duration = Math.random() * 1.5 + 3;
            if (isLeft) { cloud.style.animation = `mist-rise-left ${duration}s ease-in-out forwards`; } 
            else { cloud.style.animation = `mist-rise-right ${duration}s ease-in-out forwards`; }
            wrapper.appendChild(cloud);
            setTimeout(() => { cloud.remove(); }, (duration + delay) * 1000 + 500);
        }
        setTimeout(() => { isAnimating = false; }, 3500);
    });
</script>
"""
components.html(interactive_logo_html, height=200, scrolling=False)

# 标题和副标题
st.markdown("<h1 style='text-align: center; color: #FFFFFF; margin-top: -10px;'>夜航引路人</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #A0A0B0; font-size: 16px;'>名字是人在夜里给自己点的灯。我不替你点灯，我只帮你找火柴。</p>", unsafe_allow_html=True)

# ================= 3. 左侧侧边栏 =================
with st.sidebar:
    st.header("点亮你的线索")
    
    st.markdown("### 🌟 核心玩法")
    advanced_mode = st.toggle("✨ 开启姓名缩写专属定制", value=False)
    
    if advanced_mode:
        custom_initials = st.text_input("输入拼音首字母", placeholder="例如：ljh")
        st.caption("💡 专属模式下，字数由首字母接管，挑选更具诗意的意象词。")
        usage = "通用"
        length_limit = "由首字母个数决定"
    else:
        custom_initials = "无"
        usage = st.selectbox("这盏灯要挂在哪儿？", ["微信", "游戏", "社交平台", "小说角色", "其他"])
        length_limit = st.selectbox("字数/长度限制", ["不限", "2字", "3字", "4字", "5字", "6字"])
        
    st.markdown("---")
    
    style = st.selectbox("你想指定什么风格？", ["随机（盲盒）", "古风", "文艺", "简约", "可爱", "二次元", "日系"])
    gender = st.radio("性别倾向", ["不限", "偏男性化", "偏女性化"], horizontal=True)
    vibe = st.text_area("加点特别的灵感？（选填）", placeholder="例如：想要带点遗憾感，别太中二")
    taboo = st.text_input("有没有不想出现的字或词？（选填）", placeholder="例如：雨、英文")

# ================= 4. 主按钮和生成逻辑（无重试极速版） =================
if st.button("✨ 帮我找火柴（生成名字）", use_container_width=True):
    with st.status("正在夜色中寻找...", expanded=False) as status:
        style_text = "随机，可跨风格混搭" if "随机" in style else style
        taboo_text = taboo if taboo else "无"
        vibe_text = vibe if vibe else "无"
        
        target_len = 0
        if length_limit != "不限" and not advanced_mode:
            target_len = int(length_limit.replace("字", ""))
        
        if advanced_mode and custom_initials:
            prompt = f"""{SYSTEM_PROMPT}
【当前模式：姓名缩写专属定制】
用户的首字母是：{custom_initials}
性别倾向：{gender}
灵感：{vibe_text}
禁忌词：{taboo_text}
请严格根据首字母拼凑出纯汉字网名。数量：3。只输出 JSON。"""
        else:
            prompt = f"""{SYSTEM_PROMPT}
【当前模式：普通网名生成】
用途：{usage}
风格：{style_text}
字数限制：{length_limit}
性别倾向：{gender}
灵感：{vibe_text}
禁忌词：{taboo_text}
数量：3。只输出 JSON。"""
        
        # 只请求一次！快！
        raw = call_llm(prompt)
        
        result = []
        if raw:
            clean_raw = raw.strip().replace("```json", "").replace("```", "")
            try:
                data = json.loads(clean_raw)
                result = data[:3]
            except Exception:
                pass
                
        # 校验环节
        valid_results = []
        bad_words = ["魄", "霜", "魂", "破", "煞", "魔", "渊", "崖", "痕"]
        
        if result:
            for item in result:
                name = item["name"]
                # 1. 查违禁词
                if any(w in name for w in bad_words):
                    continue
                
                # 2. 查字数
                if target_len > 0 and len(name) != target_len:
                    continue
                
                # 3. 查拼音首字母
                if advanced_mode and custom_initials:
                    target_initials = custom_initials.lower().replace(" ", "")
                    pinyin_initials = "".join([word[0].lower() for word in lazy_pinyin(name, style=Style.FIRST_LETTER)])
                    if pinyin_initials != target_initials:
                        continue
                
                valid_results.append(item)
                
        result = valid_results

        if not result:
            result = pick_fallback(style, 3, [taboo] if taboo else [], [])
            st.warning("引路人眉头一皱，撕掉了大模型乱写的名字（字数或拼音不符），给你换了几盏旧灯：")

        status.update(label="引路人找到了答案", state="complete", expanded=False)

        st.success("灯下有三道影子，你看看哪个像你：")
        for i, item in enumerate(result, 1):
            st.info(f"**{i}. {item['name']}** \n\n 寓意：{item['meaning']}")
