"""
prompt_doctor/app.py

Streamlit shell — two panels:
  Left: domain selector → level selector → prompt editor
  Right: graded result (verdict panel) + sample answer

Features:
  - Dark theme
  - Domain selector (General, Python, JavaScript, Data Science, Cybersecurity)
  - Cumulative principles per level
  - Level unlocking: each level must be passed to unlock the next
  - Sample answer shown after grading
"""

import streamlit as st

from levels import get_levels_for_domain, DOMAINS
from runner import run_prompt
from examiner import examine

# ── Session state for progress ──
if "passed_levels" not in st.session_state:
    st.session_state["passed_levels"] = set()
if "current_domain" not in st.session_state:
    st.session_state["current_domain"] = "General"
if "domain_passed_levels" not in st.session_state:
    st.session_state["domain_passed_levels"] = {}  # domain -> set of passed levels
if "selected_level_num" not in st.session_state:
    st.session_state["selected_level_num"] = 1
if "show_final_results" not in st.session_state:
    st.session_state["show_final_results"] = False


def is_level_unlocked(domain: str, level_num: int) -> bool:
    """Level 1 is always unlocked; subsequent levels require passing the previous."""
    if level_num == 1:
        return True
    passed = st.session_state["domain_passed_levels"].get(domain, set())
    return (level_num - 1) in passed


def mark_level_passed(domain: str, level_num: int):
    """Record that a level was passed for the given domain."""
    if domain not in st.session_state["domain_passed_levels"]:
        st.session_state["domain_passed_levels"][domain] = set()
    st.session_state["domain_passed_levels"][domain].add(level_num)


def go_to_next_level():
    """Advance to the next unlocked level."""
    st.session_state["selected_level_num"] += 1


def reset_progress():
    """Reset all progress for the current domain."""
    st.session_state["domain_passed_levels"][st.session_state["current_domain"]] = set()
    st.session_state["selected_level_num"] = 1
    st.session_state["show_final_results"] = False


st.set_page_config(
    page_title="Prompt Doctor",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Dark theme via custom CSS ──
st.markdown("""
<style>
    .stApp {
        background-color: #0e1117;
        color: #e0e0e0;
    }
    h1, h2, h3, h4, h5, h6, .stMarkdown, .stCaption {
        color: #f0f0f0 !important;
    }
    .stTextArea textarea {
        background-color: #1e1e2e;
        color: #e0e0e0;
        border: 1px solid #3a3a5c;
    }
    .stTextArea textarea:focus {
        border-color: #7c3aed;
        box-shadow: 0 0 0 1px #7c3aed;
    }
    .stSelectbox label {
        color: #e0e0e0;
    }
    .stSelectbox div[data-baseweb="select"] > div {
        background-color: #1e1e2e;
        border: 1px solid #3a3a5c;
        color: #e0e0e0;
    }
    .stButton button {
        background: linear-gradient(135deg, #7c3aed, #a855f7);
        color: white;
        border: none;
        font-weight: 600;
    }
    .stButton button:hover {
        background: linear-gradient(135deg, #6d28d9, #9333ea);
        color: white;
    }
    .stCaption {
        color: #a0a0b8 !important;
    }
    .stAlert {
        background-color: #1e1e2e;
        border: 1px solid #3a3a5c;
    }
    hr {
        border-color: #3a3a5c;
    }
    .streamlit-expanderHeader {
        background-color: #1e1e2e;
        color: #e0e0e0;
    }
    .streamlit-expanderContent {
        background-color: #16162a;
        border: 1px solid #3a3a5c;
    }
    /* Sample answer box */
    .sample-answer {
        background-color: #1a1a2e;
        border: 1px solid #4a4a6a;
        border-radius: 8px;
        padding: 16px;
        margin-top: 12px;
        font-family: monospace;
        white-space: pre-wrap;
        color: #c0c0d0;
    }
</style>
""", unsafe_allow_html=True)

st.title("🩺 Prompt Doctor")
st.markdown("Write a prompt, see how it performs, and get graded on prompt-engineering principles.")

# ── Domain selector (above everything) ──
domain_options = list(DOMAINS.keys())
selected_domain = st.selectbox(
    "🌐 Choose a domain",
    options=domain_options,
    index=domain_options.index(st.session_state["current_domain"]),
    key="domain_selector",
)
st.session_state["current_domain"] = selected_domain

# Get levels for the selected domain
LEVELS = get_levels_for_domain(selected_domain)

# ── Progress indicator ──
passed_set = st.session_state["domain_passed_levels"].get(selected_domain, set())
passed_count = len(passed_set)
total_count = len(LEVELS)
if passed_count > 0:
    st.markdown(f"🏆 **Progress in {selected_domain}:** {passed_count}/{total_count} levels passed")
else:
    st.markdown(f"🔒 Complete each level in {selected_domain} to unlock the next one.")

# ── Left panel: level selector + prompt input ──
col_left, col_right = st.columns(2, gap="large")

with col_left:
    st.header("📝 Your Prompt")

    # Build level options with lock/unlock indicators
    level_options = {}
    for l in LEVELS:
        lvl = l["level"]
        if is_level_unlocked(selected_domain, lvl):
            passed_mark = "✅ " if lvl in passed_set else ""
            label = f"{passed_mark}L{lvl}: {l['title']} — {l['summary']}"
        else:
            label = f"🔒 L{lvl}: {l['title']} (locked)"
        level_options[label] = l

    # Find the first unlocked level to default-select it
    unlocked_labels = [k for k in level_options if not k.startswith("🔒")]
    default_index = 0
    if unlocked_labels:
        # Try to find the level matching selected_level_num
        target_label = None
        for k in unlocked_labels:
            if level_options[k]["level"] == st.session_state["selected_level_num"]:
                target_label = k
                break
        if target_label and target_label in list(level_options.keys()):
            default_index = list(level_options.keys()).index(target_label)
        else:
            first_unlocked = unlocked_labels[0]
            default_index = list(level_options.keys()).index(first_unlocked)

    selected_label = st.selectbox(
        "Choose a level",
        options=list(level_options.keys()),
        index=default_index,
    )
    selected_level = level_options[selected_label]
    level_num = selected_level["level"]
    # Sync session state with whatever the user selected
    st.session_state["selected_level_num"] = level_num

    # If the selected level is locked, show a warning and disable
    if not is_level_unlocked(selected_domain, level_num):
        st.warning(f"🔒 Complete Level {level_num - 1} first to unlock this level.")
    else:
        st.caption(f"**Sample input:** _{selected_level['sample_input']}_")
        st.caption(f"**Principles to satisfy ({len(selected_level['principles'])}):**")
        for p in selected_level["principles"]:
            st.caption(f"  ✅ {p['label']}: {p['description']}")

        # Prompt editor
        prompt_text = st.text_area(
            "Write your prompt below",
            height=250,
            placeholder="Enter your prompt here. It will be used as the system message.",
            key="prompt_input",
        )

        # Run + Grade button
        run_btn = st.button("🚀 Run & Grade", type="primary", use_container_width=True)

# ── Right panel: results ──
with col_right:
    st.header("📊 Verdict")

    if not is_level_unlocked(selected_domain, level_num):
        st.info("🔒 This level is locked. Pass the previous level first!")
    elif not run_btn:
        st.info("Write a prompt and click **Run & Grade** to see results here.")

    else:
        if not prompt_text.strip():
            st.error("Please write a prompt before running.")
        else:
            with st.spinner("Running your prompt on the sample input…"):
                model_output = run_prompt(prompt_text, selected_level["sample_input"])

            # If runner returned an error, show it
            if model_output.startswith("ERROR"):
                st.error(f"⚠️ Runner error: {model_output}")
            else:
                with st.spinner("Examining your prompt against the level principles…"):
                    verdict = examine(
                        level=level_num,
                        principles=selected_level["principles"],
                        student_prompt=prompt_text,
                        model_output=model_output,
                    )

                # ── Render the verdict ──
                if verdict.get("ran_ok") is False:
                    error_msg = verdict.get("error", "Unknown error")
                    st.error(f"⚠️ Examiner error: {error_msg}")
                    with st.expander("🔍 Full error details"):
                        st.json(verdict)
                else:
                    # Overall badge
                    if verdict["verdict"] == "pass":
                        st.success("✅ **PASS** — All principles satisfied!")
                        # Unlock this level for this domain
                        mark_level_passed(selected_domain, level_num)

                        # Check if all levels are completed
                        updated_passed = st.session_state["domain_passed_levels"].get(selected_domain, set())
                        all_complete = len(updated_passed) == len(LEVELS)

                        if all_complete:
                            st.balloons()
                            st.success("🎉 **Congratulations! You've completed all levels!**")
                            st.subheader("📈 Final Results Summary")
                            st.markdown("You have successfully passed all 5 levels:")
                            level_names = [l["title"] for l in LEVELS]
                            for i, name in enumerate(level_names, 1):
                                st.markdown(f"✅ **Level {i}:** {name} — Passed")
                            st.markdown("---")
                            st.markdown("🧠 **You've demonstrated skills in:** Role/Persona, Clear Instructions, Output Schema, Few-Shot Examples, Chain-of-Thought Reasoning, and Defensive Constraints.")
                            if st.button("🔄 Start Again from Level 1", type="primary", use_container_width=True, key="reset_all"):
                                reset_progress()
                                st.rerun()
                        else:
                            next_level = level_num + 1
                            st.info(f"🎉 **Level {next_level} is now unlocked!**")
                            if st.button(f"➡️ Go to Level {next_level}", type="primary", use_container_width=True, key="go_next"):
                                go_to_next_level()
                                st.rerun()
                    else:
                        st.warning("🔄 **REVISE** — Some principles need work.")

                    # Per-principle breakdown
                    st.subheader("Principle-by-Principle Breakdown")
                    for p in verdict.get("principles", []):
                        if p["pass"]:
                            st.markdown(f"✅ **{p['name']}** — Pass")
                        else:
                            st.markdown(f"❌ **{p['name']}** — Fail")
                            st.markdown(f"   > Weakness: _{p.get('weakness', 'N/A')}_")
                            st.markdown(f"   > 💡 _Coaching: {p.get('question', 'N/A')}_")
                            st.divider()

                    # ── Sample answer section ──
                    st.subheader("📋 Sample Answer")
                    st.markdown(
                        f'<div class="sample-answer">{selected_level["sample_answer"]}</div>',
                        unsafe_allow_html=True,
                    )
                    st.caption("💡 Compare your prompt to this sample. Click the button below to auto-load it and try running it.")
                    if st.button("📥 Load Sample Answer", key="load_sample"):
                        st.session_state["prompt_input"] = selected_level["sample_answer"]
                        st.rerun()

                    # Raw model output (collapsible)
                    with st.expander("📄 Raw Model Output"):
                        st.text(model_output)

                    # Full verdict JSON (collapsible)
                    with st.expander("🔍 Raw Verdict JSON"):
                        st.json(verdict)