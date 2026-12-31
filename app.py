import json
from concurrent.futures import ThreadPoolExecutor

import pdfplumber
import streamlit as st

from core import MODEL, run_baseline, run_multi_agent, verify, call_llm

st.set_page_config(page_title="BuildWise AI", layout="wide")
st.title("BuildWise AI")
st.caption(f"Evidence-grounded construction document review · model: {MODEL}. "
           "Text is sent to the model provider; do not upload confidential documents.")

file = st.file_uploader("Upload a PDF or TXT (or use the sample)", type=["pdf", "txt"])
if file is None:
    with open("sample/spec.txt", encoding="utf-8") as fh:
        document = fh.read()
elif file.name.lower().endswith(".pdf"):
    with pdfplumber.open(file) as pdf:
        document = "\n".join(p.extract_text() or "" for p in pdf.pages)
else:
    document = file.read().decode("utf-8", errors="replace")

with st.expander("Document text"):
    st.text(document)
compare = st.checkbox("Compare with a single-prompt LLM review", value=True)


def show(findings):
    for col, status in zip(st.columns(3), ["Verified", "Unsupported", "Human judgement"]):
        items = [f for f in findings if f["status"] == status]
        col.subheader(f"{status} ({len(items)})")
        for f in items:
            with col.container(border=True):
                st.write(f["claim"])
                st.caption(f"{f['agent']} · {f['type']} · {f['reason']}")
                for q in f["quotes"]:
                    st.code(q, language=None, wrap_lines=True)


def checked_baseline():
    raw = run_baseline(document)
    return [dict(f) for f in raw], verify(raw, document, call_llm)


if st.button("Run review", type="primary", disabled=not document.strip()):
    if len(document) > 40000:
        st.error("Prototype limit: 40,000 characters.")
        st.stop()
    st.session_state.pop("result", None)
    try:
        with st.spinner("Agents reviewing and verifying..."):
            with ThreadPoolExecutor() as pool:
                multi = pool.submit(run_multi_agent, document)
                base = pool.submit(checked_baseline) if compare else None
                result = {"model": MODEL, "document": document, "multi": multi.result()}
                if base:
                    result["baseline_raw"], result["baseline_checked"] = base.result()
        st.session_state.result, st.session_state.doc = result, document
        if file is None:  # keep the sample run for the presentation
            with open("report.json", "w", encoding="utf-8") as fh:
                json.dump(result, fh, indent=2)
    except Exception as e:
        st.error(f"Review failed: {e}")

if st.button("Load saved run"):
    try:
        with open("report.json", encoding="utf-8") as fh:
            saved = json.load(fh)
        if saved.get("document") == document:
            st.session_state.result, st.session_state.doc = saved, document
        else:
            st.error("The saved run is for a different document. Run the review again.")
    except FileNotFoundError:
        st.error("No saved run yet. Run the sample once first.")

result = st.session_state.get("result")
if result and st.session_state.doc == document:
    st.header("Multi-agent report")
    st.caption(f"Produced by {result['model']}")
    show(result["multi"])
    if "baseline_raw" in result:
        st.header("Single-prompt review")
        st.write("**As a normal chatbot would give it (unchecked):**")
        for f in result["baseline_raw"]:
            st.write(f"- {f['claim']}")
        st.write("**The same output after verification:**")
        show(result["baseline_checked"])
        st.info("Verified share measures traceability to the text, not accuracy. "
                "Score both against sample/answer_key.md to assess quality.")
    st.download_button("Download report (JSON)", json.dumps(result, indent=2), "report.json")