
import streamlit as st
import random
import time
import textwrap
import html

from database import save_game_result, get_history
from machine_learning.prediction import predict_difficulty, recommend_difficulty


# --------------------------------------------------
# MINDGROW - PATTERN QUEST
# --------------------------------------------------

def render_html(html_str):
    clean = textwrap.dedent(html_str).strip()
    if hasattr(st, "html"):
        st.html(clean)
    else:
        st.markdown(clean, unsafe_allow_html=True)


def apply_pattern_theme():
    render_html("""
    <style>
    .stApp {
        background: linear-gradient(135deg, #F8F5FF, #F1ECFF, #FFF5FB);
    }

    div[data-testid="stButton"] button {
        border-radius: 15px;
        border: 1px solid #D9CCFF;
        background: linear-gradient(135deg, #FFFFFF, #F1EBFF);
        color: #493477;
        font-weight: 750;
        min-height: 48px;
        transition: all 0.2s ease;
    }

    div[data-testid="stButton"] button:hover {
        border-color: #9B72F2;
        background: #E9DFFF;
        color: #39245F;
        transform: translateY(-2px);
    }

    div[data-testid="stButton"] button[kind="primary"] {
        background: linear-gradient(90deg, #8B5CF6, #C084FC);
        color: white;
        border: none;
    }

    div[data-testid="stButton"] button[kind="primary"]:hover {
        background: linear-gradient(90deg, #7443DB, #A855F7);
        color: white;
    }

    div[data-testid="stSelectbox"] label {
        color: #493477;
        font-weight: 700;
    }

    div[data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #E6DCFF;
        padding: 14px;
        border-radius: 16px;
        box-shadow: 0 4px 12px rgba(90, 60, 150, 0.06);
    }

    div[data-testid="stMetricLabel"] {
        color: #79669F;
    }

    div[data-testid="stMetricValue"] {
        color: #593B91;
        font-weight: 850;
    }
    </style>
    """)


def generate_pattern(level):
    """
    Generates structured number and symbol patterns
    for Easy, Medium and Hard difficulty levels.
    """

    if level == "Easy":
        ptype = random.choice(
            ["arithmetic", "doubling", "symbol_cycle"]
        )

        if ptype == "arithmetic":
            start = random.randint(2, 10)
            step = random.choice([2, 5, 10])
            seq = [start + step * i for i in range(4)]
            ans = start + step * 4

            rule_desc = (
                f"Count-up pattern: Adding +{step} "
                "on each step."
            )

            options = [
                ans,
                ans + step,
                max(1, ans - step),
                ans + step * 2
            ]

            return (
                [str(x) for x in seq],
                str(ans),
                [str(x) for x in options],
                rule_desc,
                "Simple Counting"
            )

        elif ptype == "doubling":
            start = random.choice([1, 2, 3])
            seq = [start * (2 ** i) for i in range(4)]
            ans = start * (2 ** 4)

            rule_desc = (
                "Doubling pattern: Multiplying by 2 "
                "at each step."
            )

            options = [
                ans,
                ans + start,
                ans * 2,
                max(2, ans - 4)
            ]

            return (
                [str(x) for x in seq],
                str(ans),
                [str(x) for x in options],
                rule_desc,
                "Doubling Numbers"
            )

        else:
            pairs = [
                ("🔴", "🔷"),
                ("⭐", "🌙"),
                ("🍎", "🍐"),
                ("🍀", "🌸")
            ]

            s1, s2 = random.choice(pairs)
            seq = [s1, s2, s1, s2]
            ans = s1

            rule_desc = (
                f"Alternating shape pattern: "
                f"{s1} followed by {s2}."
            )

            options = [s1, s2, "💎", "👑"]

            return (
                seq,
                ans,
                options,
                rule_desc,
                "Alternating Shapes"
            )

    elif level == "Medium":
        ptype = random.choice([
            "growing_step",
            "alternating_arithmetic",
            "subtraction_series"
        ])

        if ptype == "growing_step":
            start = random.randint(2, 10)
            base = 2
            seq = [start]
            cur = start

            for i in range(1, 4):
                cur += base * i
                seq.append(cur)

            ans = cur + base * 4

            rule_desc = (
                "Step-up pattern: The difference grows "
                "each time (+2, +4, +6, +8...)."
            )

            options = [
                ans,
                ans + base,
                ans - base,
                ans + base * 2
            ]

            return (
                [str(x) for x in seq],
                str(ans),
                [str(x) for x in options],
                rule_desc,
                "Variable Step"
            )

        elif ptype == "alternating_arithmetic":
            start = random.randint(10, 25)
            add_val = 5
            sub_val = 2

            seq = [start]
            cur = start

            for i in range(3):
                cur = (
                    cur + add_val
                    if i % 2 == 0
                    else cur - sub_val
                )
                seq.append(cur)

            ans = cur - sub_val

            rule_desc = (
                f"Two-step math: Add {add_val}, "
                f"then subtract {sub_val}."
            )

            options = [
                ans,
                ans + 2,
                ans - 2,
                ans + add_val
            ]

            return (
                [str(x) for x in seq],
                str(ans),
                [str(x) for x in options],
                rule_desc,
                "Alternating Math"
            )

        else:
            start = random.randint(40, 80)
            step = random.choice([5, 10])

            seq = [start - step * i for i in range(4)]
            ans = start - step * 4

            rule_desc = (
                f"Countdown pattern: Subtracting "
                f"{step} each time."
            )

            options = [
                ans,
                ans + step,
                max(1, ans - step),
                ans - 2
            ]

            return (
                [str(x) for x in seq],
                str(ans),
                [str(x) for x in options],
                rule_desc,
                "Countdown Numbers"
            )

    else:
        ptype = random.choice([
            "fibonacci",
            "squares",
            "interleaved"
        ])

        if ptype == "fibonacci":
            a, b = random.choice([
                (1, 2), (2, 3), (1, 3)
            ])

            seq = [a, b]

            for _ in range(3):
                seq.append(seq[-1] + seq[-2])

            ans = seq[-1] + seq[-2]

            rule_desc = (
                "Addition series: Each number is the "
                "sum of the previous two numbers."
            )

            options = [
                ans,
                ans + seq[-2],
                ans - 1,
                ans + 4
            ]

            return (
                [str(x) for x in seq],
                str(ans),
                [str(x) for x in options],
                rule_desc,
                "Fibonacci Addition"
            )

        elif ptype == "squares":
            seq = [(i + 1) ** 2 for i in range(4)]
            ans = 25

            rule_desc = (
                "Square numbers: 1×1=1, 2×2=4, "
                "3×3=9, 4×4=16, 5×5=25."
            )

            options = [
                ans,
                ans + 5,
                ans - 5,
                ans + 10
            ]

            return (
                [str(x) for x in seq],
                str(ans),
                [str(x) for x in options],
                rule_desc,
                "Square Numbers"
            )

        else:
            start1 = 2
            start2 = 20

            seq = [
                start1,
                start2,
                start1 + 2,
                start2 + 10,
                start1 + 4
            ]

            ans = start2 + 20

            rule_desc = (
                "Interleaved streams: One series adds "
                "+2, while the other adds +10."
            )

            options = [
                ans,
                ans - 10,
                start1 + 6,
                ans + 10
            ]

            return (
                [str(x) for x in seq],
                str(ans),
                [str(x) for x in options],
                rule_desc,
                "Dual Sequences"
            )


# --------------------------------------------------
# MAIN PATTERN GAME
# --------------------------------------------------

def show_pattern_game(user_id):

    apply_pattern_theme()

    render_html("""
    <div style="
        background: linear-gradient(
            120deg,
            #493477 0%,
            #7852C8 48%,
            #B66BE8 100%
        );
        padding: 28px;
        border-radius: 24px;
        color: white;
        margin-bottom: 22px;
        box-shadow: 0 10px 28px rgba(102, 67, 170, 0.22);
    ">
        <div style="
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 15px;
        ">
            <div>
                <span style="
                    background: rgba(255,255,255,0.18);
                    padding: 6px 13px;
                    border-radius: 20px;
                    font-size: 11px;
                    font-weight: 800;
                    letter-spacing: 1px;
                ">
                    MINDGROW • GAME 03
                </span>

                <h1 style="
                    color: white;
                    margin: 12px 0 5px 0;
                    font-size: 32px;
                    font-weight: 900;
                ">
                    🧩 Pattern Quest
                </h1>

                <p style="
                    color: #F5EFFF;
                    margin: 0;
                    font-size: 16px;
                ">
                    Spot the pattern. Think smart. Find what comes next!
                </p>
            </div>

            <div style="font-size: 58px;">🔮</div>
        </div>
    </div>
    """)

    history = [
        r for r in get_history(user_id)
        if r.get("game") == "Pattern"
    ]

    suggested = (
        recommend_difficulty(history)
        if history else "Easy"
    )

    # Session state
    if "pat_level" not in st.session_state:
        st.session_state.pat_level = "Easy"

    if "pat_puzzle" not in st.session_state:
        st.session_state.pat_puzzle = None

    if "pat_result" not in st.session_state:
        st.session_state.pat_result = None

    if "pat_started" not in st.session_state:
        st.session_state.pat_started = None

    # --------------------------------------------------
    # GAME LOBBY
    # --------------------------------------------------

    if (
        st.session_state.pat_puzzle is None
        and st.session_state.pat_result is None
    ):

        col_ctrl, col_info = st.columns([1.2, 1.8])

        with col_ctrl:
            with st.container(border=True):

                st.markdown("### 🎮 Choose Your Level")

                st.write(
                    "Choose a challenge that feels comfortable."
                )

                levels = [
                    "Easy (Simple Counting & Shapes)",
                    "Medium (Growing Steps)",
                    "Hard (Fibonacci & Squares)"
                ]

                level_choice = st.selectbox(
                    "Difficulty Mode",
                    levels,
                    index=[
                        "Easy", "Medium", "Hard"
                    ].index(st.session_state.pat_level)
                )

                selected_level = level_choice.split()[0]
                st.session_state.pat_level = selected_level

                level_info = {
                    "Easy": "🌱 Relaxed practice",
                    "Medium": "⚡ A little challenge",
                    "Hard": "🔥 Brain workout"
                }

                render_html(f"""
                <div style="
                    background: #F1EAFF;
                    padding: 13px 15px;
                    border-radius: 13px;
                    margin: 12px 0;
                    color: #563A91;
                ">
                    <b>{level_info[selected_level]}</b>
                </div>

                <div style="
                    background: #F9F4FF;
                    border-left: 5px solid #A477EF;
                    padding: 14px;
                    border-radius: 12px;
                    margin-bottom: 15px;
                    color: #493477;
                ">
                    🤖 <b>AI Suggested Level:</b>
                    <span style="
                        color: #8052CE;
                        font-weight: 900;
                    ">
                        {html.escape(str(suggested))}
                    </span>
                </div>
                """)

                if st.button(
                    "🚀 Start Pattern Quest",
                    type="primary",
                    use_container_width=True
                ):

                    seq, ans, opts, rule, cat = (
                        generate_pattern(selected_level)
                    )

                    clean_opts = list(dict.fromkeys(opts))

                    # Ensure four unique choices
                    fallback = [
                        "✨", "🌟", "💎", "👑"
                    ]

                    number = 1
                    while len(clean_opts) < 4:
                        if str(ans).isdigit():
                            candidate = str(
                                int(ans) + number * 3
                            )
                            number += 1
                        else:
                            candidate = fallback.pop(0)

                        if candidate not in clean_opts:
                            clean_opts.append(candidate)

                    random.shuffle(clean_opts)

                    st.session_state.pat_puzzle = {
                        "sequence": seq,
                        "answer": ans,
                        "options": clean_opts[:4],
                        "rule": rule,
                        "category": cat,
                        "level": selected_level
                    }

                    st.session_state.pat_started = time.time()
                    st.session_state.pat_result = None

                    st.rerun()

        with col_info:
            with st.container(border=True):

                st.markdown("### 💡 How to Play")

                steps = [
                    ("01", "Observe", "Look carefully at the numbers or shapes."),
                    ("02", "Think", "Find the rule connecting the sequence."),
                    ("03", "Choose", "Select the option that comes next."),
                    ("04", "Improve", "Learn from the explanation and your score.")
                ]

                for number, heading, description in steps:
                    render_html(f"""
                    <div style="
                        display: flex;
                        gap: 13px;
                        align-items: center;
                        padding: 11px;
                        margin: 7px 0;
                        background: #F8F5FF;
                        border-radius: 13px;
                    ">
                        <div style="
                            background: #E8DDFF;
                            color: #6945B0;
                            padding: 10px;
                            border-radius: 11px;
                            font-weight: 900;
                        ">
                            {number}
                        </div>
                        <div>
                            <b style="color: #493477;">
                                {heading}
                            </b>
                            <div style="
                                color: #786B91;
                                font-size: 13px;
                            ">
                                {description}
                            </div>
                        </div>
                    </div>
                    """)

                st.info(
                    "Take your time. There is no time limit!"
                )

        return

    # --------------------------------------------------
    # ACTIVE PUZZLE
    # --------------------------------------------------

    if (
        st.session_state.pat_result is None
        and st.session_state.pat_puzzle is not None
    ):

        puz = st.session_state.pat_puzzle

        level = puz["level"]
        seq = puz["sequence"]
        ans = puz["answer"]
        options = puz["options"]

        st.markdown("### 🔍 What's the Next Move?")

        st.caption(
            f"🧠 {puz['category']}  •  "
            f"Level: {level}"
        )

        st.write(
            "Study the sequence and find the missing item."
        )

        # Sequence cards
        seq_cols = st.columns(len(seq) + 1)

        for i, item in enumerate(seq):
            with seq_cols[i]:
                safe_item = html.escape(str(item))

                render_html(f"""
                <div style="
                    background: linear-gradient(
                        145deg, #FFFFFF, #F0E8FF
                    );
                    border: 2px solid #DCCBFF;
                    border-radius: 17px;
                    padding: 16px 5px;
                    text-align: center;
                    min-height: 105px;
                    box-shadow: 0 5px 13px rgba(90,60,150,0.07);
                ">
                    <div style="
                        color: #907AB5;
                        font-size: 11px;
                        font-weight: 800;
                    ">
                        STEP {i + 1}
                    </div>
                    <div style="
                        font-size: 34px;
                        font-weight: 900;
                        color: #563A91;
                        margin-top: 9px;
                    ">
                        {safe_item}
                    </div>
                </div>
                """)

        with seq_cols[-1]:
            render_html("""
            <div style="
                background: linear-gradient(
                    145deg, #FFF4D9, #FFE6B7
                );
                border: 2px dashed #EAB85B;
                border-radius: 17px;
                padding: 16px 5px;
                text-align: center;
                min-height: 105px;
            ">
                <div style="
                    color: #A77A27;
                    font-size: 11px;
                    font-weight: 800;
                ">
                    NEXT
                </div>
                <div style="
                    font-size: 34px;
                    margin-top: 9px;
                ">
                    ❔
                </div>
            </div>
            """)

        st.write("")
        st.markdown("#### 🎯 Pick Your Answer")

        opt_cols = st.columns(4)

        for idx, opt in enumerate(options):
            with opt_cols[idx]:

                if st.button(
                    f"{opt}",
                    key=f"pat_opt_{idx}",
                    use_container_width=True
                ):

                    elapsed = max(
                        0.5,
                        round(
                            time.time()
                            - st.session_state.pat_started,
                            2
                        )
                    )

                    is_correct = (
                        str(opt).strip()
                        == str(ans).strip()
                    )

                    mistakes = 0 if is_correct else 1
                    accuracy = 100.0 if is_correct else 0.0

                    speed_bonus = max(
                        0,
                        int(30 - elapsed)
                    )

                    score = (
                        100 + speed_bonus
                        if is_correct else 20
                    )

                    ml_result = predict_difficulty(
                        game="Pattern",
                        current_difficulty=level,
                        score=score,
                        accuracy=accuracy,
                        time_taken=elapsed,
                        mistakes=mistakes
                    )

                    save_game_result(
                        user_id=user_id,
                        game="Pattern",
                        difficulty=level,
                        score=score,
                        accuracy=accuracy,
                        time_taken=elapsed,
                        correct=1 if is_correct else 0,
                        total=1,
                        mistakes=mistakes,
                        recommended_difficulty=(
                            ml_result["recommended_difficulty"]
                        )
                    )

                    st.session_state.pat_result = {
                        "is_correct": is_correct,
                        "user_choice": opt,
                        "ans": ans,
                        "rule": puz["rule"],
                        "category": puz["category"],
                        "level": level,
                        "elapsed": elapsed,
                        "score": score,
                        "accuracy": accuracy,
                        "mistakes": mistakes,
                        "ml": ml_result
                    }

                    st.rerun()

        st.write("")

        if st.button(
            "⬅ Exit to Game Menu",
            use_container_width=True
        ):

            for key in [
                "pat_puzzle",
                "pat_result",
                "pat_started"
            ]:
                st.session_state[key] = None

            st.rerun()

        return

    # --------------------------------------------------
    # RESULTS & SCOREBOARD
    # --------------------------------------------------

    res = st.session_state.pat_result

    if res is not None:

        if res["is_correct"]:
            st.balloons()
            headline = "🏆 Pattern Master! Well Done!"
            message = "You spotted the pattern correctly!"
            result_color = "#E8F8EE"
            border_color = "#55B889"
        else:
            headline = "🌟 Good Try! Keep Practising!"
            message = "Every puzzle is a chance to learn something new."
            result_color = "#FFF4E4"
            border_color = "#E6AC52"

        render_html(f"""
        <div style="
            background: {result_color};
            border-left: 6px solid {border_color};
            border-radius: 17px;
            padding: 20px;
            margin-bottom: 18px;
        ">
            <h2 style="
                color: #493477;
                margin: 0 0 7px 0;
            ">
                {headline}
            </h2>
            <p style="
                color: #75658F;
                margin: 0;
            ">
                {message}
            </p>
        </div>
        """)

        st.caption(
            f"Level: {res['level']}  •  "
            f"Category: {res['category']}"
        )

        m1, m2, m3, m4 = st.columns(4)

        with m1:
            st.metric(
                "🎯 Accuracy",
                f"{res['accuracy']:.0f}%"
            )

        with m2:
            st.metric(
                "⭐ Score",
                f"{res['score']} pts"
            )

        with m3:
            st.metric(
                "⏱️ Time",
                f"{res['elapsed']}s"
            )

        with m4:
            st.metric(
                "❌ Errors",
                res["mistakes"]
            )

        # Answer explanation
        safe_answer = html.escape(str(res["ans"]))
        safe_choice = html.escape(str(res["user_choice"]))
        safe_rule = html.escape(str(res["rule"]))

        render_html(f"""
        <div style="
            background: #F2ECFF;
            border: 1px solid #DDCEFF;
            border-radius: 17px;
            padding: 20px;
            margin: 18px 0;
        ">
            <div style="
                color: #855CC4;
                font-size: 12px;
                font-weight: 900;
                letter-spacing: 1px;
            ">
                🧩 PATTERN EXPLANATION
            </div>

            <h3 style="
                color: #493477;
                margin: 9px 0;
            ">
                Correct Answer: {safe_answer}
            </h3>

            <p style="
                color: #786B91;
                margin: 0 0 8px 0;
            ">
                Your choice: {safe_choice}
            </p>

            <p style="
                color: #594A73;
                margin: 0;
                font-size: 15px;
            ">
                {safe_rule}
            </p>
        </div>
        """)

        # ML recommendation
        ml = res["ml"]
        rec_diff = ml["recommended_difficulty"]

        safe_method = html.escape(str(ml["method"]).upper())
        safe_reason = html.escape(str(ml["reason"]))
        safe_rec = html.escape(str(rec_diff))

        render_html(f"""
        <div style="
            background: linear-gradient(
                120deg, #F0E8FF, #FCEEFF
            );
            border-left: 6px solid #A477EF;
            border-radius: 17px;
            padding: 20px;
            margin: 16px 0;
        ">
            <div style="
                color: #855CC4;
                font-size: 12px;
                font-weight: 900;
                letter-spacing: 1px;
            ">
                🤖 AI LEARNING RECOMMENDATION
                ({safe_method})
            </div>

            <h3 style="
                color: #493477;
                margin: 9px 0;
            ">
                Next Level: {safe_rec}
            </h3>

            <p style="
                color: #786B91;
                margin: 0;
            ">
                {safe_reason}
            </p>
        </div>
        """)

        # Action buttons
        st.markdown("### 🚀 What's Next?")

        btn_c1, btn_c2 = st.columns(2)

        with btn_c1:
            if st.button(
                "🔄 Play Again",
                type="primary",
                use_container_width=True
            ):

                for key in [
                    "pat_puzzle",
                    "pat_result",
                    "pat_started"
                ]:
                    st.session_state[key] = None

                st.rerun()

        with btn_c2:
            if st.button(
                f"⚡ Try {rec_diff} Level",
                use_container_width=True
            ):

                st.session_state.pat_level = rec_diff

                for key in [
                    "pat_puzzle",
                    "pat_result",
                    "pat_started"
                ]:
                    st.session_state[key] = None

                st.rerun()
