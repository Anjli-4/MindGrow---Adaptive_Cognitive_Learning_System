import streamlit as st
import random
import time
import textwrap

from database import save_game_result, get_history
from machine_learning.prediction import predict_difficulty, recommend_difficulty

SYMBOLS = ["🍎", "⭐", "💎", "🚀", "🍀", "⚡", "👑", "🪐"]
SYMBOL_NAMES = {
    "🍎": "Apple",
    "⭐": "Star",
    "💎": "Gem",
    "🚀": "Rocket",
    "🍀": "Clover",
    "⚡": "Bolt",
    "👑": "Crown",
    "🪐": "Planet"
}


def render_html(html_str):
    clean = textwrap.dedent(html_str).strip()
    if hasattr(st, "html"):
        st.html(clean)
    else:
        st.markdown(clean, unsafe_allow_html=True)


def show_memory_game(user_id):
    # Arcade Game Header
    render_html("""
    <div style="background: linear-gradient(135deg, #161129 0%, #2A134D 45%, #7928CA 75%, #FF007F 100%);
                padding: 26px 32px; border-radius: 22px; color: white; margin-bottom: 20px;
                border: 2px solid rgba(255, 0, 127, 0.4);
                box-shadow: 0 12px 30px rgba(121, 40, 202, 0.3);">
        <div style="display:flex; justify-content:space-between; align-items:center;">
            <div>
                <span style="background: #FFD166; color: #161129; 
                             padding: 4px 14px; border-radius: 20px; font-size: 11px; font-weight: 900; letter-spacing: 1.5px;">
                    ACTIVITY 1: WORKING MEMORY
                </span>
                <h1 style="color:white; margin: 8px 0 4px 0; font-size: 32px; font-weight: 900;">
                    🧠 Memory Matrix Challenge
                </h1>
                <p style="color: #FFF8F0; opacity: 0.95; margin: 0; font-size: 17px;">
                    Remember the order of friendly symbols, hide them when you feel ready, and tap to recall.
                </p>
            </div>
            <div style="font-size: 50px;">🌟</div>
        </div>
    </div>
    """)

    history = [r for r in get_history(user_id) if r.get("game") == "Memory"]
    suggested = recommend_difficulty(history) if history else "Easy"

    # Default starts at "Easy" for a senior-friendly gentle experience
    if "mem_level" not in st.session_state:
        st.session_state.mem_level = "Easy"
    if "mem_sequence" not in st.session_state:
        st.session_state.mem_sequence = None
    if "mem_hidden" not in st.session_state:
        st.session_state.mem_hidden = False
    if "mem_user_picks" not in st.session_state:
        st.session_state.mem_user_picks = []
    if "mem_result" not in st.session_state:
        st.session_state.mem_result = None
    if "mem_started" not in st.session_state:
        st.session_state.mem_started = None

    # Step 1: Configuration & Lobby
    if st.session_state.mem_sequence is None:
        col_ctrl, col_info = st.columns([1.2, 1.8])

        with col_ctrl:
            with st.container(border=True):
                st.markdown("#### ⚙️ Choose Difficulty Level")
                st.write("We recommend starting at **Easy**:")

                level_choice = st.selectbox(
                    "Difficulty Mode:",
                    ["Easy (3 items - Recommended)", "Medium (4 items - Optional)", "Hard (5 items - Optional)"],
                    index=["Easy", "Medium", "Hard"].index(st.session_state.mem_level)
                )
                selected_level = level_choice.split()[0]
                st.session_state.mem_level = selected_level

                render_html(f"""
                <div style="margin: 12px 0 16px 0; padding: 12px 14px; background: #F8F9FE; 
                            border-radius: 14px; border-left: 5px solid #FF007F; font-size: 15px;">
                    🤖 <b>AI Suggested Level:</b> <code style="font-size:16px; font-weight:900; color:#FF007F;">{suggested}</code>
                </div>
                """)

                if st.button("▶ Start Memory Practice", type="primary", use_container_width=True):
                    item_count = {"Easy": 3, "Medium": 4, "Hard": 5}[selected_level]
                    st.session_state.mem_sequence = random.sample(SYMBOLS, item_count)
                    st.session_state.mem_hidden = False
                    st.session_state.mem_user_picks = []
                    st.session_state.mem_result = None
                    st.session_state.mem_started = time.time()
                    st.rerun()

        with col_info:
            with st.container(border=True):
                st.markdown("#### 📖 Simple How-To Guide")
                st.markdown("""
                - **Step 1:** Look at the friendly symbols shown on the screen. Take as much time as you like.
                - **Step 2:** When you have remembered their order, click **Hide Symbols**.
                - **Step 3:** Tap the symbol buttons below in the exact same order.
                - **Step 4:** Click **Check My Answer** to see your score and feedback!
                
                *Tip: There is no rush! Take your time and enjoy learning.*
                """)
        return

    sequence = st.session_state.mem_sequence
    item_count = len(sequence)
    level = st.session_state.mem_level

    # Step 2: Memorize Phase
    if not st.session_state.mem_hidden:
        st.markdown("### 👀 Step 1: Study & Memorize the Symbols")
        st.write("Take your time to remember the order of these symbols from left to right:")

        cols = st.columns(item_count)
        colors = ["#FF007F", "#00D2FF", "#FFD166", "#06D6A0", "#7928CA"]

        for i, (col, sym) in enumerate(zip(cols, sequence)):
            accent = colors[i % len(colors)]
            with col:
                render_html(f"""
                <div style="background: white; border: 3px solid {accent}; border-radius: 20px;
                            padding: 24px 10px; text-align: center; box-shadow: 0 8px 22px rgba(0,0,0,0.06);">
                    <span style="font-size: 13px; font-weight: 900; color: {accent}; 
                                 background: {accent}22; padding: 4px 12px; border-radius: 12px;">
                        POSITION #{i+1}
                    </span>
                    <div style="font-size: 60px; margin: 15px 0 8px 0;">{sym}</div>
                    <div style="font-size: 16px; color: #1A102F; font-weight: 800;">{SYMBOL_NAMES.get(sym, '')}</div>
                </div>
                """)

        render_html("<div style='height: 25px;'></div>")

        c1, c2, c3 = st.columns([1, 1.8, 1])
        with c2:
            if st.button("🙈 I Have Memorized Them! (Hide Symbols)", type="primary", use_container_width=True):
                st.session_state.mem_hidden = True
                st.session_state.mem_user_picks = []
                st.rerun()
        return

    # Step 3: Recall Phase
    if st.session_state.mem_result is None:
        user_picks = st.session_state.mem_user_picks

        st.markdown("### 🧠 Step 2: Reconstruct the Sequence")
        st.write("Click on the buttons below to fill each slot in the original order:")

        # Slots display
        slot_cols = st.columns(item_count)
        for i in range(item_count):
            with slot_cols[i]:
                if i < len(user_picks):
                    sym = user_picks[i]
                    render_html(f"""
                    <div style="background: #FDF4F8; border: 3px solid #FF007F; border-radius: 18px;
                                padding: 18px 8px; text-align: center;">
                        <span style="font-size: 13px; font-weight: 900; color: #FF007F;">SLOT {i+1}</span>
                        <div style="font-size: 48px; margin: 4px 0;">{sym}</div>
                        <div style="font-size: 13px; font-weight: 800; color: #1A102F;">{SYMBOL_NAMES.get(sym, '')}</div>
                    </div>
                    """)
                else:
                    render_html(f"""
                    <div style="background: white; border: 3px dashed #CBD5E0; border-radius: 18px;
                                padding: 18px 8px; text-align: center; opacity: 0.85;">
                        <span style="font-size: 13px; font-weight: 800; color: #718096;">SLOT {i+1}</span>
                        <div style="font-size: 48px; margin: 4px 0; color: #CBD5E0;">❓</div>
                        <div style="font-size: 13px; color: #A0AEC0;">Waiting...</div>
                    </div>
                    """)

        render_html("<div style='height: 20px;'></div>")

        # Large, clear symbol buttons for senior accessibility
        st.markdown("##### 👆 Click a symbol to add it:")
        key_cols = st.columns(4)
        for idx, s in enumerate(SYMBOLS):
            with key_cols[idx % 4]:
                btn_disabled = len(user_picks) >= item_count
                if st.button(f"{s} {SYMBOL_NAMES.get(s, '')}", key=f"key_{s}_{idx}", 
                             disabled=btn_disabled, use_container_width=True):
                    user_picks.append(s)
                    st.session_state.mem_user_picks = user_picks
                    st.rerun()

        render_html("<div style='height: 20px;'></div>")

        act_col1, act_col2 = st.columns([1, 1.2])
        with act_col1:
            if st.button("🧹 Clear & Start Over", use_container_width=True, disabled=(len(user_picks) == 0)):
                st.session_state.mem_user_picks = []
                st.rerun()

        with act_col2:
            can_submit = len(user_picks) == item_count
            if st.button("✓ Check My Sequence", type="primary", use_container_width=True, disabled=not can_submit):
                elapsed = max(1.0, round(time.time() - st.session_state.mem_started, 2))
                correct = sum(1 for u, t in zip(user_picks, sequence) if u == t)
                mistakes = item_count - correct
                accuracy = round((correct / item_count) * 100, 1)
                
                # Arcade score formula
                speed_bonus = max(0, int(30 - elapsed * 1.0))
                score = int(correct * 30 + speed_bonus)

                # Machine Learning Adaptive Recommendation
                ml_result = predict_difficulty(
                    game="Memory",
                    current_difficulty=level,
                    score=score,
                    accuracy=accuracy,
                    time_taken=elapsed,
                    mistakes=mistakes
                )

                # Save to CSV
                save_game_result(
                    user_id=user_id,
                    game="Memory",
                    difficulty=level,
                    score=score,
                    accuracy=accuracy,
                    time_taken=elapsed,
                    correct=correct,
                    total=item_count,
                    mistakes=mistakes,
                    recommended_difficulty=ml_result["recommended_difficulty"]
                )

                st.session_state.mem_result = {
                    "correct": correct,
                    "total": item_count,
                    "accuracy": accuracy,
                    "score": score,
                    "elapsed": elapsed,
                    "mistakes": mistakes,
                    "sequence": sequence,
                    "user_picks": user_picks,
                    "ml": ml_result
                }
                st.rerun()
        return

    # Step 4: Results & Scoreboard
    res = st.session_state.mem_result
    if res is not None:
        if res["accuracy"] == 100:
            st.balloons()
            headline = "🎉 Wonderful Recall! You Remembered All Symbols!"
        elif res["accuracy"] >= 60:
            headline = "👏 Great Practice! Your Memory is Working Well!"
        else:
            headline = "💪 Good Effort! Every Session Strengthens Memory!"

        with st.container(border=True):
            st.markdown(f"## {headline}")
            st.write(f"**Level:** {level} • **Time Taken:** {res['elapsed']} seconds")

            m1, m2, m3, m4 = st.columns(4)
            with m1:
                st.metric("Accuracy", f"{res['accuracy']:.0f}%")
            with m2:
                st.metric("Score", f"{res['score']} pts")
            with m3:
                st.metric("Time Taken", f"{res['elapsed']}s")
            with m4:
                st.metric("Errors", f"{res['mistakes']}")

            render_html("<hr style='border: none; height: 1px; background: #E2E8F0; margin: 15px 0;'>")

            st.markdown("##### 🔍 Symbol Check:")
            cmp_cols = st.columns(res["total"])
            for i in range(res["total"]):
                target_s = res["sequence"][i]
                user_s = res["user_picks"][i]
                is_match = (target_s == user_s)
                with cmp_cols[i]:
                    with st.container(border=True):
                        st.caption("✅ Match" if is_match else "❌ Miss")
                        st.markdown(f"<div style='font-size:36px; text-align:center;'>{user_s}</div>", unsafe_allow_html=True)
                        st.caption(f"Original: {target_s}")

            # Machine Learning Recommendation
            ml = res["ml"]
            rec_diff = ml["recommended_difficulty"]
            
            render_html(f"""
            <div style="background: #FDF4F8; border-left: 6px solid #FF007F; border-radius: 14px; padding: 18px 22px; margin: 20px 0 10px 0;">
                <span style="font-size: 12px; font-weight: 900; color: #FF007F; letter-spacing: 1px;">
                    🤖 AI LEARNING RECOMMENDATION ({ml['method'].upper()})
                </span>
                <h4 style="color: #1A102F; margin: 6px 0;">Next Recommended Level: <span style="color:#FF007F;">{rec_diff}</span></h4>
                <p style="color: #4A5568; margin: 0; font-size: 15px;">
                    {ml['reason']}
                </p>
            </div>
            """)

        # Action Buttons
        btn_c1, btn_c2 = st.columns(2)
        with btn_c1:
            if st.button("🔄 Play Again (Same Level)", type="primary", use_container_width=True):
                for k in ["mem_sequence", "mem_hidden", "mem_user_picks", "mem_result", "mem_started"]:
                    st.session_state[k] = None
                st.rerun()

        with btn_c2:
            if st.button(f"⚡ Accept Suggested Level ({rec_diff})", use_container_width=True):
                st.session_state.mem_level = rec_diff
                for k in ["mem_sequence", "mem_hidden", "mem_user_picks", "mem_result", "mem_started"]:
                    st.session_state[k] = None
                st.rerun()
