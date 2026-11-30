import streamlit as st
import random
import time
import textwrap

from database import save_game_result, get_history
from Machine_learning.prediction import predict_difficulty, recommend_difficulty

TARGET_PAIRS = [
    {"target": "🎯", "base": "🎪", "desc": "Target among Circuses"},
    {"target": "💎", "base": "🔷", "desc": "Diamond among Shapes"},
    {"target": "⚡", "base": "🌟", "desc": "Lightning Bolt among Stars"},
    {"target": "🚀", "base": "🛸", "desc": "Rocket among Saucers"},
    {"target": "🍎", "base": "🍅", "desc": "Apple among Tomatoes"},
    {"target": "🍀", "base": "🌿", "desc": "Lucky Clover among Leaves"},
    {"target": "👑", "base": "🎩", "desc": "Crown among Top Hats"}
]


def render_html(html_str):
    clean = textwrap.dedent(html_str).strip()
    if hasattr(st, "html"):
        st.html(clean)
    else:
        st.markdown(clean, unsafe_allow_html=True)


def show_attention_game(user_id):
    # Arcade Game Header
    render_html("""
    <div style="background: linear-gradient(135deg, #161129 0%, #2A134D 45%, #FF6B35 75%, #FFD166 100%);
                padding: 26px 32px; border-radius: 22px; color: white; margin-bottom: 20px;
                border: 2px solid rgba(255, 107, 53, 0.4);
                box-shadow: 0 12px 30px rgba(255, 107, 53, 0.3);">
        <div style="display:flex; justify-content:space-between; align-items:center;">
            <div>
                <span style="background: #161129; color: #FFD166; 
                             padding: 4px 14px; border-radius: 20px; font-size: 11px; font-weight: 900; letter-spacing: 1.5px;">
                    ACTIVITY 2: ATTENTION & SCANNING
                </span>
                <h1 style="color:white; margin: 8px 0 4px 0; font-size: 32px; font-weight: 900;">
                    🎯 Focus Finder Challenge
                </h1>
                <p style="color: #FFF8F0; opacity: 0.95; margin: 0; font-size: 17px;">
                    Scan the distractor grid and find the one unique target. Relaxing, high-contrast, and fun for all ages.
                </p>
            </div>
            <div style="font-size: 50px;">🔍</div>
        </div>
    </div>
    """)

    history = [r for r in get_history(user_id) if r.get("game") == "Attention"]
    suggested = recommend_difficulty(history) if history else "Easy"

    # Default starts at "Easy" for a senior-friendly gentle experience
    if "att_level" not in st.session_state:
        st.session_state.att_level = "Easy"
    if "att_target" not in st.session_state:
        st.session_state.att_target = None
    if "att_grid" not in st.session_state:
        st.session_state.att_grid = None
    if "att_mistakes" not in st.session_state:
        st.session_state.att_mistakes = 0
    if "att_result" not in st.session_state:
        st.session_state.att_result = None
    if "att_started" not in st.session_state:
        st.session_state.att_started = None

    # Step 1: Configuration & Lobby
    if st.session_state.att_target is None and st.session_state.att_result is None:
        col_ctrl, col_info = st.columns([1.2, 1.8])

        with col_ctrl:
            with st.container(border=True):
                st.markdown("#### ⚙️ Choose Difficulty Level")
                st.write("We recommend starting at **Easy**:")

                level_choice = st.selectbox(
                    "Difficulty Mode:",
                    ["Easy (3x3 Grid - 9 Large Tiles)", "Medium (4x4 Grid - 16 Tiles)", "Hard (5x5 Grid - 25 Tiles)"],
                    index=["Easy", "Medium", "Hard"].index(st.session_state.att_level)
                )
                selected_level = level_choice.split()[0]
                st.session_state.att_level = selected_level

                render_html(f"""
                <div style="margin: 12px 0 16px 0; padding: 12px 14px; background: #FFF9F5; 
                            border-radius: 14px; border-left: 5px solid #FF6B35; font-size: 15px;">
                    🤖 <b>AI Suggested Level:</b> <code style="font-size:16px; font-weight:900; color:#FF6B35;">{suggested}</code>
                </div>
                """)

                if st.button("▶ Start Focus Practice", type="primary", use_container_width=True):
                    grid_dim = {"Easy": 3, "Medium": 4, "Hard": 5}[selected_level]
                    pair = random.choice(TARGET_PAIRS)
                    total_cells = grid_dim * grid_dim
                    target_pos = random.randrange(total_cells)

                    grid = [pair["base"]] * total_cells
                    grid[target_pos] = pair["target"]

                    st.session_state.att_grid = grid
                    st.session_state.att_target = target_pos
                    st.session_state.att_target_sym = pair["target"]
                    st.session_state.att_base_sym = pair["base"]
                    st.session_state.att_desc = pair["desc"]
                    st.session_state.att_mistakes = 0
                    st.session_state.att_dim = grid_dim
                    st.session_state.att_started = time.time()
                    st.session_state.att_result = None
                    st.rerun()

        with col_info:
            with st.container(border=True):
                st.markdown("#### 📖 Simple How-To Guide")
                st.markdown("""
                - **Step 1:** Look at the target symbol shown in the mission card above.
                - **Step 2:** Scan across the grid to find the one symbol that is different.
                - **Step 3:** Click on that symbol!
                - **Step 4:** If you click the wrong one by mistake, do not worry — simply keep looking until you find it!
                
                *Tip: Take your time. Enjoy the visual search!*
                """)
        return

    # Step 2: Active Gameplay Round
    if st.session_state.att_result is None and st.session_state.att_grid is not None:
        dim = st.session_state.att_dim
        target_sym = st.session_state.att_target_sym
        base_sym = st.session_state.att_base_sym
        level = st.session_state.att_level

        with st.container(border=True):
            st.markdown(f"### 🎯 Target Mission: Find the **{target_sym}** among the {base_sym}")
            st.caption(f"Grid size: {dim}x{dim} • Mistakes so far: {st.session_state.att_mistakes}")

        # Interactive Grid of Large Tiles
        grid = st.session_state.att_grid
        for row in range(dim):
            cols = st.columns(dim)
            for col in range(dim):
                idx = row * dim + col
                tile_sym = grid[idx]
                with cols[col]:
                    if st.button(tile_sym, key=f"att_tile_{idx}", use_container_width=True):
                        if idx == st.session_state.att_target:
                            elapsed = max(0.5, round(time.time() - st.session_state.att_started, 2))
                            mistakes = st.session_state.att_mistakes
                            
                            accuracy = max(20.0, round(100.0 - (mistakes * 20.0), 1))
                            speed_factor = max(0, int(35 - elapsed * 2.0))
                            score = max(20, int(80 + speed_factor - (mistakes * 10)))

                            ml_result = predict_difficulty(
                                game="Attention",
                                current_difficulty=level,
                                score=score,
                                accuracy=accuracy,
                                time_taken=elapsed,
                                mistakes=mistakes
                            )

                            save_game_result(
                                user_id=user_id,
                                game="Attention",
                                difficulty=level,
                                score=score,
                                accuracy=accuracy,
                                time_taken=elapsed,
                                correct=1,
                                total=1 + mistakes,
                                mistakes=mistakes,
                                recommended_difficulty=ml_result["recommended_difficulty"]
                            )

                            st.session_state.att_result = {
                                "level": level,
                                "elapsed": elapsed,
                                "mistakes": mistakes,
                                "accuracy": accuracy,
                                "score": score,
                                "target": target_sym,
                                "base": base_sym,
                                "ml": ml_result
                            }
                            st.rerun()
                        else:
                            st.session_state.att_mistakes += 1
                            st.toast(f"That was {tile_sym}. Keep looking for {target_sym}!", icon="🔍")
                            st.rerun()

        render_html("<div style='height: 15px;'></div>")
        if st.button("Cancel & Return to Menu", use_container_width=True):
            for k in ["att_target", "att_grid", "att_mistakes", "att_result", "att_started"]:
                st.session_state[k] = None
            st.rerun()
        return

    # Step 3: Results & Scoreboard
    res = st.session_state.att_result
    if res is not None:
        if res["mistakes"] == 0:
            st.balloons()
            headline = "🎉 Wonderful Focus! You Found the Target Instantly!"
        else:
            headline = "🎯 Excellent Job! You Found the Hidden Symbol!"

        with st.container(border=True):
            st.markdown(f"## {headline}")
            st.write(f"**Level:** {res['level']} • **Target:** {res['target']}")

            m1, m2, m3, m4 = st.columns(4)
            with m1:
                st.metric("Accuracy", f"{res['accuracy']:.0f}%")
            with m2:
                st.metric("Score", f"{res['score']} pts")
            with m3:
                st.metric("Search Time", f"{res['elapsed']}s")
            with m4:
                st.metric("Errors", f"{res['mistakes']}")

            # Machine Learning Recommendation
            ml = res["ml"]
            rec_diff = ml["recommended_difficulty"]
            
            render_html(f"""
            <div style="background: #FFF9F5; border-left: 6px solid #FF6B35; border-radius: 14px; padding: 18px 22px; margin: 20px 0 10px 0;">
                <span style="font-size: 12px; font-weight: 900; color: #FF6B35; letter-spacing: 1px;">
                    🤖 AI LEARNING RECOMMENDATION ({ml['method'].upper()})
                </span>
                <h4 style="color: #1A102F; margin: 6px 0;">Next Recommended Level: <span style="color:#FF6B35;">{rec_diff}</span></h4>
                <p style="color: #4A5568; margin: 0; font-size: 15px;">
                    {ml['reason']}
                </p>
            </div>
            """)

        # Action Buttons
        btn_c1, btn_c2 = st.columns(2)
        with btn_c1:
            if st.button("🔄 Play Again (Same Level)", type="primary", use_container_width=True):
                for k in ["att_target", "att_grid", "att_mistakes", "att_result", "att_started"]:
                    st.session_state[k] = None
                st.rerun()

        with btn_c2:
            if st.button(f"⚡ Accept Suggested Level ({rec_diff})", use_container_width=True):
                st.session_state.att_level = rec_diff
                for k in ["att_target", "att_grid", "att_mistakes", "att_result", "att_started"]:
                    st.session_state[k] = None
                st.rerun()
