import streamlit as st
import pandas as pd
from pathlib import Path
from src.db import init_db, add_example, list_examples, save_annotation, save_preference, export_jsonl, stats
from src.quality import validate_example, annotation_summary

st.set_page_config(page_title="LLM Training & Alignment Workbench", page_icon="🧪", layout="wide")
init_db()

st.title("🧪 LLM Training & Alignment Workbench")
st.caption("A small, auditable pipeline for instruction data, response annotation, preference labels and training-data export.")

with st.sidebar:
    st.header("Project status")
    s = stats()
    st.metric("Instruction examples", s["examples"])
    st.metric("Rubric annotations", s["annotations"])
    st.metric("Preference pairs", s["preferences"])
    st.divider()
    page = st.radio("Workspace", ["Dataset Builder", "Response Annotation", "Preference Ranking", "Quality & Export", "About"])

if page == "Dataset Builder":
    st.subheader("1. Create an instruction example")
    st.write("Add a task and two candidate answers. For this starter version, candidates can be pasted from any model or written manually.")
    with st.form("new_example"):
        instruction = st.text_area("User instruction", height=100, placeholder="Explain the difference between precision and recall with a simple example.")
        context = st.text_area("Optional context", height=70)
        c1 = st.text_area("Candidate response A", height=140)
        c2 = st.text_area("Candidate response B", height=140)
        domain = st.selectbox("Domain", ["General", "Education", "Coding", "Finance", "Science", "Customer Support", "Other"])
        difficulty = st.select_slider("Difficulty", options=["Beginner", "Intermediate", "Advanced"])
        submitted = st.form_submit_button("Save example", type="primary")
    if submitted:
        issues = validate_example(instruction, c1, c2)
        if issues:
            st.error("Please fix: " + "; ".join(issues))
        else:
            eid = add_example(instruction, context, c1, c2, domain, difficulty)
            st.success(f"Saved example #{eid}. Continue to annotation and preference ranking.")

    st.subheader("Existing examples")
    rows = list_examples()
    if rows:
        st.dataframe(pd.DataFrame(rows)[["id","domain","difficulty","instruction","created_at"]], use_container_width=True, hide_index=True)
    else:
        st.info("No examples yet. Add one above or load the demo dataset from the command line.")

elif page == "Response Annotation":
    st.subheader("2. Score candidate responses with a rubric")
    rows = list_examples()
    if not rows:
        st.warning("Create or load an example first.")
    else:
        options = {f'#{r["id"]} · {r["instruction"][:75]}': r for r in rows}
        selected = st.selectbox("Choose example", list(options.keys()))
        r = options[selected]
        st.markdown("**Instruction**")
        st.info(r["instruction"])
        if r["context"]:
            st.markdown("**Context**")
            st.write(r["context"])
        st.markdown("**Candidate A**")
        st.write(r["response_a"])
        st.markdown("**Candidate B**")
        st.write(r["response_b"])
        st.caption("Score each response from 1 (poor) to 5 (excellent). Use the rubric definitions in docs/ANNOTATION_GUIDELINES.md.")
        with st.form("annotate"):
            cols = st.columns(2)
            scores = {}
            for col, label, key in [(cols[0],"A","a"),(cols[1],"B","b")]:
                with col:
                    st.markdown(f"**Response {label}**")
                    scores[key] = {
                        "accuracy": st.slider(f"{label}: Factual accuracy", 1, 5, 3, key=f"{key}_acc"),
                        "instruction_following": st.slider(f"{label}: Instruction following", 1, 5, 3, key=f"{key}_if"),
                        "completeness": st.slider(f"{label}: Completeness", 1, 5, 3, key=f"{key}_comp"),
                        "clarity": st.slider(f"{label}: Clarity", 1, 5, 3, key=f"{key}_clar"),
                    }
                    scores[key]["notes"] = st.text_area(f"{label}: Evidence / notes", key=f"{key}_notes")
            if st.form_submit_button("Save rubric scores", type="primary"):
                save_annotation(r["id"], "A", scores["a"])
                save_annotation(r["id"], "B", scores["b"])
                st.success("Annotations saved.")

elif page == "Preference Ranking":
    st.subheader("3. Build preference data (chosen vs rejected)")
    rows = list_examples()
    if not rows:
        st.warning("Create or load an example first.")
    else:
        options = {f'#{r["id"]} · {r["instruction"][:75]}': r for r in rows}
        selected = st.selectbox("Choose example", list(options.keys()), key="pref_example")
        r = options[selected]
        st.markdown("**Instruction**")
        st.info(r["instruction"])
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("### Response A")
            st.write(r["response_a"])
        with col2:
            st.markdown("### Response B")
            st.write(r["response_b"])
        with st.form("preference"):
            winner = st.radio("Which response is better overall?", ["A", "B", "Tie / neither"], horizontal=True)
            reason = st.text_area("Why? Cite specific evidence, not just a preference.")
            confidence = st.select_slider("Confidence", options=["Low", "Medium", "High"], value="Medium")
            if st.form_submit_button("Save preference", type="primary"):
                if winner != "Tie / neither" and len(reason.strip()) < 12:
                    st.error("Please provide a specific rationale (at least 12 characters).")
                else:
                    save_preference(r["id"], winner, reason, confidence)
                    st.success("Preference label saved.")

elif page == "Quality & Export":
    st.subheader("4. Dataset quality checks")
    rows = list_examples()
    if rows:
        df = pd.DataFrame(rows)
        st.dataframe(df[["id","domain","difficulty","instruction"]], use_container_width=True, hide_index=True)
        st.write("Basic checks: missing fields, duplicate instructions, and short candidate responses.")
        duplicates = int(df["instruction"].duplicated().sum())
        missing = int(df[["instruction","response_a","response_b"]].isna().sum().sum())
        short = sum(len(str(x).strip()) < 30 for x in df["response_a"]) + sum(len(str(x).strip()) < 30 for x in df["response_b"])
        c1,c2,c3 = st.columns(3)
        c1.metric("Duplicate instructions", duplicates)
        c2.metric("Missing core fields", missing)
        c3.metric("Short responses (<30 chars)", short)
        st.caption("These are screening signals, not proof of correctness. Human review is still required.")
    else:
        st.info("No records to validate yet.")

    st.subheader("Export training data")
    st.write("Exports: SFT JSONL from chosen responses and DPO-style preference JSONL from ranked pairs.")
    if st.button("Generate exports", type="primary"):
        paths = export_jsonl()
        st.success("Exports generated.")
        for label, path in paths.items():
            if Path(path).exists():
                st.download_button(f"Download {label}", data=Path(path).read_bytes(), file_name=Path(path).name)
    st.write("Annotation summary")
    summary = annotation_summary()
    if summary:
        st.dataframe(pd.DataFrame(summary), use_container_width=True, hide_index=True)
    else:
        st.caption("No annotations yet.")

else:
    st.subheader("What this project demonstrates")
    st.markdown("""
    - **Data curation:** structured instruction/response examples and basic quality screening.
    - **Human feedback:** rubric-based annotation with evidence notes.
    - **Preference data:** chosen/rejected labels with rationale and confidence.
    - **Training readiness:** export formats suitable for supervised fine-tuning (SFT) and preference optimisation workflows.
    - **Auditability:** records are stored locally in SQLite with timestamps.

    This is a portfolio prototype, not a claim that a model has been trained or improved. Report actual experiments only after running them.
    """)
    st.info("Next milestone: add a baseline model, collect a small reviewed dataset, fine-tune a compact model, and compare it on a held-out evaluation set.")
