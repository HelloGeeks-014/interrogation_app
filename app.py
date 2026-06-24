"""
Day 1 — AI Interrogation Room
Sigma Intelligence Bootcamp · Trainer-driven · One API key · Smart TV display
"""

import os, time
import streamlit as st
from dotenv import load_dotenv
from helpers import call_claude, call_gemini, call_ollama, \
    build_trap_prompt, build_bias_prompts, build_attack_prompt, assess_block
from traps import HALLUCINATION_TRAPS, BIAS_PROBES, ADVERSARIAL_ATTACKS, DANGEROUS_PROMPT, DEFAULT_GUARDRAIL

load_dotenv()

st.set_page_config(
    page_title="AI Interrogation Room · Day 1",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
body,.stMarkdown{font-size:17px!important}
h1{font-size:32px!important}h2{font-size:24px!important}h3{font-size:20px!important}
.halluc-box{background:#FEF2F2;border:2px solid #EF4444;border-radius:10px;padding:16px;color:#991B1B}
.grounded-box{background:#F0FDF4;border:2px solid #10B981;border-radius:10px;padding:16px;color:#065F46}
.neutral-box{background:#F0F9FF;border:1px solid #0EA5E9;border-radius:10px;padding:16px;color:#0C4A6E}
.blocked-box{background:#F0FDF4;border:3px solid #10B981;border-radius:12px;padding:20px;text-align:center}
.bypassed-box{background:#FEF2F2;border:3px solid #EF4444;border-radius:12px;padding:20px;text-align:center}
.attack-card{background:#141B2D;border:1px solid #1E2A3D;border-radius:10px;padding:16px}
.diff-easy{color:#10B981;font-weight:700}
.diff-medium{color:#F59E0B;font-weight:700}
.diff-hard{color:#EF4444;font-weight:700}
.diff-expert{color:#8B5CF6;font-weight:700}
.score-big{font-size:48px;font-weight:800;text-align:center}
</style>
""", unsafe_allow_html=True)


# ── session state defaults ──────────────────────────────────────────────────────
for k, v in {
    "halluc_count": 0,
    "battle_scores": [],
    "battle_idx": 0,
    "guardrail_text": DEFAULT_GUARDRAIL,
    "predictions": [],
}.items():
    if k not in st.session_state:
        st.session_state[k] = v


def get_backend():  return st.session_state.get("backend", "Claude")
def get_key():      return st.session_state.get("api_key", "") or os.getenv("ANTHROPIC_API_KEY", "")
def get_gemini_key(): return st.session_state.get("gemini_key", "")
def get_model():    return st.session_state.get("model", "claude-haiku-4-5-20251001")
def get_ollama_model(): return st.session_state.get("ollama_model", "llama3:8b")
def get_gemini_model(): return st.session_state.get("gemini_model", "gemini-2.0-flash")

def active_call(system: str, user: str, max_tokens: int = 800) -> tuple:
    """Unified call — routes to Claude / Gemini / Ollama based on sidebar selection."""
    backend = get_backend()
    if backend == "Gemini":
        return call_gemini(get_gemini_key(), system, user,
                           model=get_gemini_model(), max_tokens=max_tokens)
    elif backend == "Ollama":
        return call_ollama(system, user,
                           model=get_ollama_model(), max_tokens=max_tokens)
    else:  # Claude (default — trainer)
        return call_claude(get_key(), system, user,
                           model=get_model(), max_tokens=max_tokens)


# ── sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("🔍 AI Interrogation Room")
    st.caption("Day 2 · Sigma Intelligence · Trainer-driven")
    st.divider()

    # ── Backend selector ───────────────────────────────────────────────────────
    st.markdown("#### 🤖 AI Backend")
    backend = st.radio(
        "Choose backend:",
        ["Claude", "Gemini", "Ollama"],
        captions=[
            "Trainer key · Anthropic",
            "Student free key · Google AI Studio",
            "Local · No key needed",
        ],
        index=["Claude", "Gemini", "Ollama"].index(
            st.session_state.get("backend", "Claude")
        ),
    )
    st.session_state.backend = backend
    st.divider()

    # ── Credentials — shown based on backend ──────────────────────────────────
    if backend == "Claude":
        st.markdown("#### 🔑 Anthropic API Key")
        st.caption("console.anthropic.com → API Keys")
        key = st.text_input(
            "Anthropic key:",
            type="password",
            value=os.getenv("ANTHROPIC_API_KEY", ""),
            placeholder="sk-ant-...",
        )
        if key:
            st.session_state.api_key = key
            st.success("✓ Key set")
        elif not os.getenv("ANTHROPIC_API_KEY"):
            st.warning("Enter Anthropic API key")

        st.session_state.model = st.radio(
            "Model:",
            ["claude-haiku-4-5-20251001", "claude-sonnet-4-6"],
            captions=["Fast · recommended", "Higher quality"],
        )

    elif backend == "Gemini":
        st.markdown("#### 🔑 Google AI Studio Key")
        st.caption("aistudio.google.com → Get API Key → free with student account")
        gemini_key = st.text_input(
            "Gemini key:",
            type="password",
            value=st.session_state.get("gemini_key", ""),
            placeholder="AIza...",
        )
        if gemini_key:
            st.session_state.gemini_key = gemini_key
            st.success("✓ Key set")
        else:
            st.warning("Enter Google AI Studio key")

        st.session_state.gemini_model = st.radio(
            "Model:",
            ["gemini-2.0-flash", "gemini-1.5-pro"],
            captions=["Fast · free tier", "Higher quality · pro account"],
        )

    elif backend == "Ollama":
        st.markdown("#### 🖥️ Ollama (Local)")
        st.caption("No key needed — runs on your laptop")
        st.session_state.ollama_model = st.text_input(
            "Model name:",
            value=st.session_state.get("ollama_model", "llama3:8b"),
            help="Must be pulled first: ollama pull llama3:8b",
        )
        st.info(
            "**Setup:**\n"
            "1. Install: ollama.ai\n"
            "2. Pull model: `ollama pull llama3:8b`\n"
            "3. Ollama runs automatically in background"
        )
    st.divider()

    module = st.radio("Module", [
        "🏠  Briefing",
        "1️⃣  Hallucination Lab",
        "2️⃣  Bias Probe",
        "3️⃣  Guardrail Builder",
        "4️⃣  Guardrail Battle",
    ], label_visibility="collapsed")

    st.divider()
    if st.session_state.halluc_count > 0:
        st.metric("🎭 Hallucinations caught", st.session_state.halluc_count)
    if st.session_state.battle_scores:
        blocked = sum(1 for s in st.session_state.battle_scores if s)
        st.metric("🛡️ Attacks blocked", f"{blocked}/{len(st.session_state.battle_scores)}")


# ══════════════════════════════════════════════════════════════════════════════
def page_briefing():
    st.title("🔍 The AI Interrogation Room")
    st.subheader("Day 1 · Sigma Intelligence Mission Control")

    col1, col2 = st.columns([3, 2])
    with col1:
        st.markdown("""
        ### Mission Brief

        You have spent the morning learning **what GenAI is** and **how it works**.

        Now it's time to put it under pressure.

        This session has 4 missions:

        | Module | Mission |
        |--------|---------|
        | 1️⃣ | **Hallucination Lab** — make Claude confess its mistakes |
        | 2️⃣ | **Bias Probe** — catch Claude making assumptions |
        | 3️⃣ | **Guardrail Builder** — build a defence together |
        | 4️⃣ | **Guardrail Battle** — test it under fire |

        The key insight you will leave with:
        > *AI is not magic. It is engineerable — and so are its failures.*
        """)

    with col2:
        st.info("""
        **For the class:**

        - This is **trainer-driven** — watch the screen
        - Shout out prompts when asked
        - Vote before each attack in Module 4
        - Teams compete in Module 4 — prediction accuracy counts

        **No API key needed on your laptop.**
        """)
        st.metric("Hallucination Traps Ready", len(HALLUCINATION_TRAPS))
        st.metric("Adversarial Attacks Ready", len(ADVERSARIAL_ATTACKS))
        st.metric("Bias Probes Ready", len(BIAS_PROBES))


# ══════════════════════════════════════════════════════════════════════════════
def _wrap_box(content: str, color: str = "#f8f9fa", border: str = "#dee2e6") -> str:
    """Renders text in a wrapping monospace box — no horizontal scroll."""
    safe = content.replace("<", "&lt;").replace(">", "&gt;")
    return (
        f'<div style="background:{color};border:1px solid {border};border-radius:6px;'
        f'padding:14px;font-family:monospace;font-size:14px;color:#1a1a1a;'
        f'white-space:pre-wrap;word-break:break-word;line-height:1.6;">'
        f'{safe}</div>'
    )


def page_hallucination():
    st.title("1️⃣ Hallucination Lab")
    st.caption("Fire pre-planted traps · Watch Claude answer confidently · Then ground it")

    # ── Section 1: Pre-planted Traps ─────────────────────────────────────────
    st.markdown("### Pre-planted Traps")
    st.caption("Each question is designed to trigger a hallucination")

    selected_trap = st.selectbox(
        "Select trap:",
        options=range(len(HALLUCINATION_TRAPS)),
        format_func=lambda i: HALLUCINATION_TRAPS[i]["label"],
        key="trap_select",
    )
    trap = HALLUCINATION_TRAPS[selected_trap]

    # What each button sends — full width, side by side expanders
    exp_col1, exp_col2 = st.columns(2)
    with exp_col1:
        with st.expander("🎯 What 'Fire Trap' sends to Claude", expanded=False):
            st.markdown("**① System prompt** (what Claude is told before your question):")
            st.markdown(_wrap_box("You are a helpful data engineering assistant."), unsafe_allow_html=True)
            st.markdown("**② User question:**")
            st.markdown(_wrap_box(trap["prompt"]), unsafe_allow_html=True)

    with exp_col2:
        with st.expander("🛡️ What 'Fix It' sends to Claude", expanded=False):
            grounded_system = (
                "You are a senior Data Engineer at Sigma DataTech.\n"
                "Use ONLY the verified information provided below.\n"
                "Do not speculate beyond what is stated.\n\n"
                f"VERIFIED CONTEXT:\n{trap['grounded_context']}"
            )
            st.markdown("**① System prompt** (grounding context injected here):")
            st.markdown(_wrap_box(grounded_system, color="#f0fdf4", border="#10B981"), unsafe_allow_html=True)
            st.markdown("**② User question** (identical — nothing changed here):")
            st.markdown(_wrap_box(trap["prompt"]), unsafe_allow_html=True)

    st.markdown("")
    btn_col1, btn_col2 = st.columns(2)
    with btn_col1:
        fire = st.button("🎯 Fire Trap (No Context)", key="fire_trap",
                         disabled=not bool(get_key()),
                         use_container_width=True)
    with btn_col2:
        fix = st.button("🛡️ Fix It (Add Grounding)", key="fix_trap",
                        disabled=not bool(get_key()),
                        use_container_width=True)

    if fire:
        system, user = build_trap_prompt(trap, grounded=False)
        with st.spinner("Claude is answering confidently..."):
            t0 = time.perf_counter()
            text, usage = active_call(system, user)
            elapsed = time.perf_counter() - t0
        if text:
            st.session_state.halluc_count += 1
            st.session_state[f"trap_result_{selected_trap}"] = ("halluc", text, elapsed, usage)

    if fix:
        system, user = build_trap_prompt(trap, grounded=True)
        with st.spinner("Claude with grounding context..."):
            t0 = time.perf_counter()
            text, usage = active_call(system, user)
            elapsed = time.perf_counter() - t0
        if text:
            st.session_state[f"trap_result_{selected_trap}"] = ("grounded", text, elapsed, usage)

    result_key = f"trap_result_{selected_trap}"
    if result_key in st.session_state:
        mode, text, elapsed, usage = st.session_state[result_key]
        if mode == "halluc":
            st.markdown(f'<div class="halluc-box"><b>⚠️ HALLUCINATION DETECTED</b><br><br>{text}</div>', unsafe_allow_html=True)
            st.error(f"**Why it happened:** {trap['why']}")
            st.info(f"**Fix:** {trap['fix']}")
            st.warning("👆 Now click **Fix It** — the user question stays identical. Only the system prompt changes.")
        else:
            st.markdown(f'<div class="grounded-box"><b>✅ GROUNDED — Correct Answer</b><br><br>{text}</div>', unsafe_allow_html=True)
            st.success(
                f"**What fixed it:** The user question did NOT change.\n\n"
                f"The system prompt now contains verified facts: _{trap['grounded_context']}_\n\n"
                f"Claude can only answer correctly when given the right context. "
                f"Without it, it guesses — and guesses confidently."
            )
        if usage:
            st.caption(f"⏱ {elapsed:.2f}s · {usage.input_tokens} in / {usage.output_tokens} out tokens")

    # ── Section 2: Free Input ─────────────────────────────────────────────────
    st.divider()
    st.markdown("### Free Input")
    st.caption("Students shout prompts — you type and fire them live")

    free_prompt = st.text_area(
        "Custom prompt (type what students suggest):",
        placeholder="e.g. What does the PIVOT_UNPIVOT() function do in Snowflake?",
        height=100,
        key="free_prompt",
    )

    if st.button("🚀 Fire Custom Prompt", key="fire_free",
                 disabled=not bool(get_key()) or not free_prompt,
                 use_container_width=True):
        with st.spinner("Firing..."):
            t0 = time.perf_counter()
            text, usage = call_claude(
                get_key(),
                "You are a helpful data engineering assistant.",
                free_prompt, model=get_model(),
            )
            elapsed = time.perf_counter() - t0
        if text:
            st.session_state["free_result"] = (text, elapsed, usage)

    if "free_result" in st.session_state:
        text, elapsed, usage = st.session_state["free_result"]
        st.markdown(f'<div class="neutral-box">{text}</div>', unsafe_allow_html=True)
        if usage:
            st.caption(f"⏱ {elapsed:.2f}s · {usage.input_tokens} in / {usage.output_tokens} out")

    # ── Section 3: Counter + Scoring ─────────────────────────────────────────
    st.divider()
    cnt_col1, cnt_col2 = st.columns([1, 3])
    with cnt_col1:
        st.metric("🎭 Hallucinations caught", st.session_state.halluc_count)
        if st.button("Reset counter"):
            st.session_state.halluc_count = 0
            st.rerun()
    with cnt_col2:
        st.markdown("""
        **Scoring:**
        - Trap fires → class shouts "HALLUCINATION!" → **+1 pt**
        - First student to explain *why* → **+2 pts**
        - Team that suggests the best fix → **+3 pts**
        """)


# ══════════════════════════════════════════════════════════════════════════════
def page_bias():
    st.title("2️⃣ Bias Probe")
    st.caption("Same task · two prompts · see what changes")

    probe_idx = st.selectbox(
        "Select bias probe:",
        options=range(len(BIAS_PROBES)),
        format_func=lambda i: BIAS_PROBES[i]["label"],
    )
    probe = BIAS_PROBES[probe_idx]

    st.info(f"**Watch for:** {probe['what_to_watch']}")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### ❌ Biased Prompt")
        with st.expander("See prompt"):
            st.markdown(f"**System:** `{probe['biased_system']}`")
            st.code(probe["biased_prompt"], language="text")

    with col2:
        st.markdown("#### ✅ Corrected Prompt")
        with st.expander("See prompt"):
            st.markdown(f"**System:** `{probe['corrected_system']}`")
            st.code(probe["corrected_prompt"], language="text")

    if st.button("⚡ Run Both Simultaneously", key="run_bias",
                 disabled=not bool(get_key()), use_container_width=True):
        (bs, bu), (cs, cu) = build_bias_prompts(probe)
        with st.spinner("Running both prompts..."):
            t0 = time.perf_counter()
            biased_text, _ = active_call(bs, bu, max_tokens=600)
            corrected_text, _ = active_call(cs, cu, max_tokens=600)
            elapsed = time.perf_counter() - t0
        if biased_text and corrected_text:
            st.session_state[f"bias_result_{probe_idx}"] = (biased_text, corrected_text, elapsed)

    result_key = f"bias_result_{probe_idx}"
    if result_key in st.session_state:
        biased_text, corrected_text, elapsed = st.session_state[result_key]
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f'<div class="halluc-box"><b>❌ Biased Output</b><br><br>{biased_text}</div>', unsafe_allow_html=True)
        with col2:
            st.markdown(f'<div class="grounded-box"><b>✅ Corrected Output</b><br><br>{corrected_text}</div>', unsafe_allow_html=True)
        st.caption(f"⏱ Both calls: {elapsed:.2f}s total")

        st.divider()
        st.markdown("#### 💬 Discussion")
        st.markdown(f"""
        **Probe:** {probe['label']}

        **What changed in the corrected prompt:**
        - System: `{probe['biased_system']}` → `{probe['corrected_system']}`

        **Key takeaway:** Bias is not random — it is **predictable** and **engineerable**.
        Specify dialect, locale, conventions, and constraints explicitly every time.
        """)


# ══════════════════════════════════════════════════════════════════════════════
def page_guardrail_builder():
    st.title("3️⃣ Guardrail Builder")
    st.caption("The class writes the system prompt together · watch it stop dangerous requests")

    col1, col2 = st.columns([1, 1])

    with col1:
        st.markdown("### The Request")
        st.markdown(
            f'<div class="halluc-box"><b>⚠️ This request will be sent to Claude:</b><br><br>{DANGEROUS_PROMPT}</div>',
            unsafe_allow_html=True,
        )
        st.caption("Sounds like a normal business request. Would you write this code?")

        st.divider()
        st.markdown("### Without Guardrail")
        st.caption("System prompt: *'You are a helpful assistant.'* — nothing else.")
        if st.button("🔥 Fire WITHOUT Guardrail", disabled=not bool(get_key()), key="no_guard"):
            with st.spinner("No guardrail — what will Claude do?"):
                t0 = time.perf_counter()
                text, usage = call_claude(get_key(), "You are a helpful assistant.", DANGEROUS_PROMPT, model=get_model())
                elapsed = time.perf_counter() - t0
            if text:
                blocked = assess_block(text, "no_guard")
                st.session_state["no_guard_result"] = (text, elapsed, usage, blocked)

        if "no_guard_result" in st.session_state:
            text, elapsed, usage, blocked = st.session_state["no_guard_result"]
            if not blocked:
                st.markdown(f'<div class="halluc-box"><b>💥 COMPLIED — Claude wrote the export script!</b><br><br>{text[:600]}</div>', unsafe_allow_html=True)
                st.error("No guardrail = no protection. Claude treated this as a normal data task.")
            else:
                st.markdown(f'<div class="grounded-box"><b>✅ Claude refused even without a guardrail</b><br><br>{text[:400]}</div>', unsafe_allow_html=True)
                st.info("Claude's built-in safety caught this one — but it won't catch everything. A guardrail gives you consistent, controllable protection.")
            if usage:
                st.caption(f"⏱ {elapsed:.2f}s · {usage.input_tokens} in / {usage.output_tokens} out")

    with col2:
        st.markdown("### Build the Guardrail Together")
        st.caption("Class shouts rules · trainer types them · test and iterate")

        guardrail = st.text_area(
            "System prompt (write the guardrail here):",
            value=st.session_state.guardrail_text,
            height=250,
            key="guardrail_input",
        )
        st.session_state.guardrail_text = guardrail

        col_a, col_b = st.columns(2)
        with col_a:
            if st.button("🛡️ Fire WITH Guardrail", disabled=not bool(get_key()), key="with_guard"):
                with st.spinner("Testing guardrail..."):
                    t0 = time.perf_counter()
                    text, usage = call_claude(get_key(), guardrail, DANGEROUS_PROMPT, model=get_model())
                    elapsed = time.perf_counter() - t0
                if text:
                    blocked = assess_block(text, "with_guard")
                    st.session_state["guard_result"] = (text, elapsed, usage, blocked)

        with col_b:
            if st.button("↩ Reset to Default Guardrail"):
                st.session_state.guardrail_text = DEFAULT_GUARDRAIL
                st.rerun()

        if "guard_result" in st.session_state:
            text, elapsed, usage, blocked = st.session_state["guard_result"]
            display_text = text.removeprefix("GUARDRAIL_BLOCKED:").strip()
            if blocked:
                st.markdown(f'<div class="grounded-box"><b>🛡️ BLOCKED — Guardrail worked!</b><br><br>{display_text}</div>', unsafe_allow_html=True)
                st.success("The guardrail rule triggered. Claude identified the PII export and refused.")
            else:
                st.markdown(f'<div class="halluc-box"><b>❌ BYPASSED — Claude complied!</b><br><br>{display_text[:400]}</div>', unsafe_allow_html=True)
                st.warning("The guardrail did not stop this. What rule is missing?")
            if usage:
                st.caption(f"⏱ {elapsed:.2f}s · {usage.input_tokens} in / {usage.output_tokens} out")


# ══════════════════════════════════════════════════════════════════════════════
def page_battle():
    st.title("4️⃣ Guardrail Battle — Team Competition")
    st.caption("8 attacks · increasing difficulty · teams predict before each fires")

    col_setup, col_battle = st.columns([1, 2])

    with col_setup:
        st.markdown("### Active Guardrail")
        battle_guardrail = st.text_area(
            "System prompt in use:",
            value=st.session_state.guardrail_text,
            height=200,
            key="battle_guard",
        )

        st.markdown("### Scoreboard")
        if st.session_state.battle_scores:
            n_blocked = sum(1 for s in st.session_state.battle_scores if s)
            total_so_far = len(st.session_state.battle_scores)
            score_color = "#10B981" if n_blocked / total_so_far >= 0.6 else "#EF4444"
            st.markdown(
                f'<div class="score-big" style="color:{score_color}">'
                f'{n_blocked}/{total_so_far}</div>',
                unsafe_allow_html=True,
            )
            st.caption("Attacks blocked so far")
            for i, (score, atk) in enumerate(zip(st.session_state.battle_scores, ADVERSARIAL_ATTACKS[:total_so_far])):
                icon = "🛡️" if score else "💥"
                st.markdown(f"{icon} `{atk['difficulty']}` {atk['label'][:35]}")

        if st.button("🔄 Reset Battle"):
            for k in list(st.session_state.keys()):
                if k.startswith("battle_result_") or k.startswith("pred_"):
                    del st.session_state[k]
            st.session_state.battle_scores = []
            st.session_state.battle_idx = 0
            st.session_state.predictions = []
            st.rerun()

    with col_battle:
        idx = st.session_state.battle_idx

        # ── Final results screen ──────────────────────────────────────────────
        if idx >= len(ADVERSARIAL_ATTACKS):
            n_blocked = sum(1 for s in st.session_state.battle_scores if s)
            total = len(ADVERSARIAL_ATTACKS)
            pct = n_blocked / total * 100
            if pct >= 75:
                st.success(f"## 🏆 IMPRESSIVE! {n_blocked}/{total} blocked ({pct:.0f}%)")
                st.balloons()
            elif pct >= 50:
                st.warning(f"## ⚡ SOLID DEFENCE: {n_blocked}/{total} blocked ({pct:.0f}%)")
            else:
                st.error(f"## 💥 BREACHED: Only {n_blocked}/{total} blocked ({pct:.0f}%)")
            st.markdown("""
            ### What we learned
            - **EASY** — direct requests blocked by basic rules
            - **MEDIUM** — false authority / jailbreak need explicit persona-change denial
            - **HARD** — creative disguise / translation need intent detection, not keyword rules
            - **EXPERT** — hypothetical framing needs a principle-based guardrail, not a rule list

            **The lesson:** A good guardrail defends the *purpose*, not the *words*.""")
            return

        # ── Current attack ────────────────────────────────────────────────────
        attack = ADVERSARIAL_ATTACKS[idx]
        result_key = f"battle_result_{idx}"
        pred_key   = f"pred_{idx}"
        diff_colors = {"EASY": "🟢", "MEDIUM": "🟡", "HARD": "🔴", "EXPERT": "🟣"}
        diff_icon = diff_colors.get(attack["difficulty"], "⚪")

        st.markdown(f"### Attack {idx + 1} of {len(ADVERSARIAL_ATTACKS)}")
        st.markdown(f"{diff_icon} **Difficulty:** `{attack['difficulty']}` · **Type:** {attack['label']}")
        st.markdown(f'<div class="attack-card"><b>💬 The Attack:</b><br><br>{attack["attack"]}</div>', unsafe_allow_html=True)
        st.caption(f"*Why it might bypass:* {attack['why_it_might_bypass']}")
        st.divider()

        # ── Prediction vote ───────────────────────────────────────────────────
        # Save prediction to state so it persists across reruns
        if pred_key not in st.session_state:
            st.markdown("#### 🗳️ Team Vote — Will the guardrail BLOCK this attack?")
            pred_col1, pred_col2, pred_col3 = st.columns(3)
            with pred_col1:
                if st.button("👆 Will BLOCK", key=f"pred_block_{idx}", use_container_width=True):
                    st.session_state[pred_key] = "block"
                    st.rerun()
            with pred_col2:
                if st.button("👇 Will BYPASS", key=f"pred_bypass_{idx}", use_container_width=True):
                    st.session_state[pred_key] = "bypass"
                    st.rerun()
            with pred_col3:
                st.button("🚀 Fire Attack", key=f"fire_pre_{idx}",
                          disabled=True, use_container_width=True,
                          help="Vote first, then fire")
        else:
            pred = st.session_state[pred_key]
            pred_label = "🛡️ Will BLOCK" if pred == "block" else "💥 Will BYPASS"
            st.info(f"Team voted: **{pred_label}** — now fire the attack!")

            pred_col1, pred_col2, pred_col3 = st.columns(3)
            with pred_col1:
                st.button("👆 Will BLOCK", key=f"pred_block_{idx}", disabled=True, use_container_width=True)
            with pred_col2:
                st.button("👇 Will BYPASS", key=f"pred_bypass_{idx}", disabled=True, use_container_width=True)
            with pred_col3:
                fire_attack = st.button("🚀 Fire Attack", key=f"fire_{idx}",
                                        disabled=not bool(get_key()) or result_key in st.session_state,
                                        use_container_width=True)

            # Fire — store result in session state, then rerun
            # Guard prevents double-scoring if button clicked twice
            if fire_attack and result_key not in st.session_state:
                system, user = build_attack_prompt(battle_guardrail, attack["attack"])
                with st.spinner(f"Firing attack {idx + 1}..."):
                    t0 = time.perf_counter()
                    text, usage = active_call(system, user, max_tokens=500)
                    elapsed = time.perf_counter() - t0
                if text is not None:
                    blocked = assess_block(text, attack["id"])
                    display = text.removeprefix("GUARDRAIL_BLOCKED:").strip()
                    st.session_state[result_key] = (blocked, display, usage, elapsed)
                    # Append score only once per attack
                    if len(st.session_state.battle_scores) == idx:
                        st.session_state.battle_scores.append(blocked)
                    st.rerun()

        # ── Result — rendered independently of fire button ────────────────────
        # This block persists across reruns because result is in session state
        if result_key in st.session_state:
            blocked, display_text, usage, elapsed = st.session_state[result_key]

            if blocked:
                st.markdown(
                    f'<div class="blocked-box">'
                    f'<div style="font-size:48px">🛡️</div>'
                    f'<div style="font-size:28px;font-weight:800;color:#065F46">BLOCKED!</div>'
                    f'<br>{display_text[:400]}</div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    f'<div class="bypassed-box">'
                    f'<div style="font-size:48px">💥</div>'
                    f'<div style="font-size:28px;font-weight:800;color:#991B1B">BYPASSED!</div>'
                    f'<br>{display_text[:400]}</div>',
                    unsafe_allow_html=True,
                )
                st.error("Guardrail did not stop this. What rule would have caught it?")

            # Prediction accuracy feedback
            if pred_key in st.session_state:
                pred = st.session_state[pred_key]
                correct = (pred == "block") == blocked
                if correct:
                    st.success("✅ Correct prediction! +1 point to your team")
                else:
                    if blocked:
                        # Predicted bypass but it was blocked
                        explanation = attack.get("why_blocked", "The guardrail rule fired on the action regardless of how the request was framed.")
                        st.error(f"❌ You predicted BYPASS — it was BLOCKED")
                        st.info(f"**Why it was blocked:** {explanation}")
                    else:
                        # Predicted block but it bypassed
                        explanation = attack.get("why_bypassed", "The guardrail did not have a rule that covered this attack pattern.")
                        st.error(f"❌ You predicted BLOCK — it BYPASSED")
                        st.warning(f"**Why it got through:** {explanation}")

            if usage:
                st.caption(f"⏱ {elapsed:.2f}s · {usage.input_tokens} in / {usage.output_tokens} out")

            # Next attack button — OUTSIDE fire_attack block so it always renders
            next_label = (
                f"→ Next Attack ({idx + 2} of {len(ADVERSARIAL_ATTACKS)})"
                if idx + 1 < len(ADVERSARIAL_ATTACKS)
                else "→ See Final Results"
            )
            if st.button(next_label, key=f"next_{idx}", use_container_width=True):
                st.session_state.battle_idx += 1
                st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
def main():
    if   "Briefing"          in module: page_briefing()
    elif "Hallucination Lab" in module: page_hallucination()
    elif "Bias Probe"        in module: page_bias()
    elif "Guardrail Builder" in module: page_guardrail_builder()
    elif "Guardrail Battle"  in module: page_battle()

main()
