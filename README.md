# BuildWise AI

**Evidence-grounded multi-agent construction document review**

BuildWise AI is an exploratory research prototype that investigates how AI can help construction professionals identify ambiguities, conflicting requirements, information gaps and potential risks without treating generated statements as established facts.

## Research motivation

The project draws on Toluwanimi Ogunade's research interests in responsible AI, algorithmic fairness and digital transformation in construction. The central question is whether evidence checks can make AI-assisted document review more transparent and useful for professional decision-making.

## How it works

1. A requirements agent identifies missing or ambiguous requirements.
2. A risk agent identifies potential risks and conflicts.
3. A deterministic Python check searches for the quoted evidence in the source document after normalising text. Claims with unmatched quotations are marked unsupported.
4. A separate LLM verification call assesses whether eligible quotations support the claim in context. Missing information is referred for human judgement when quotation matching cannot establish absence.
5. Findings are grouped as **Verified**, **Unsupported** or **Human judgement**. The interface can also display a single-prompt review before and after verification.

The application accepts text-based PDF and TXT files and exports a JSON report. It includes a synthetic sample and a saved demonstration that can be loaded without running a new AI review.

## Setup (Windows PowerShell)

Use a fresh Python environment in the repository folder. Python 3.13 was used in the original development environment; Python 3.15.3 was also used successfully by the applicant for local tests and a live review.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest
```

Create a Gemini API key at https://aistudio.google.com/apikey. Set the key in the same terminal and launch the app:

```powershell
$env:GEMINI_API_KEY="your_key_here"
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Keep your API key private. The OpenAI Python client is used with Google's Gemini-compatible API endpoint. The default model is `gemini-3.5-flash-lite`; set `BUILDWISE_MODEL` to another compatible model if necessary. API availability and charges depend on the provider and account.

## Demonstration and evaluation

Open the app and select **Load saved run** to inspect the bundled report, or select **Run review** for a fresh API-backed analysis. Keep the comparison checkbox selected to include the single-prompt baseline.

Use `sample/answer_key.md` to assess coverage of six reference issues, count duplicates and examine unsupported or missed findings. Finding counts alone are not an accuracy metric. The reference is provisional and the single synthetic specification is an illustrative test, not a benchmark.

Four automated tests cover quotation matching, rejection of fabricated quotations, referral of missing information to a human and classification of a supported quotation. They use a mocked verifier, not live API calls. The applicant also reports completing a live review locally.

## Project structure

```text
buildwise-ai/
├── app.py                 # Streamlit interface
├── core.py                # Agent prompts and verification logic
├── requirements.txt       # Python dependencies
├── report.json             # Saved sample demonstration
├── sample/
│   ├── spec.txt            # Synthetic construction specification
│   └── answer_key.md       # Evaluation reference
└── tests/
    └── test_verify.py      # Automated verification tests
```

## Limitations and future development

- “Verified” means the quotation was found and the LLM judged it supportive, not that the finding is professionally correct or compliant.
- The agents and verifier use the same model and may share blind spots. The verifier is a separate call, not an independent model.
- Findings can overlap across agents. Deduplication and systematic coverage scoring are future improvements.
- Text-based PDFs only; scanned documents, tables and PDF text extraction artefacts can affect results. Document text is limited to 40,000 characters for live review.
- Uploaded text is sent to the model provider. Use synthetic or authorised non-confidential documents. This tool is not a substitute for professional engineering, safety or contractual review.
- Further testing on varied specifications, repeated runs and expert-reviewed references is needed before making claims about comparative accuracy.

## Contributions

Project concept and construction research framing: Toluwanimi Ogunade. The prototype was developed with technical assistance from a collaborator and AI-assisted development. The applicant configured the local environment, ran the automated tests and tested the application with the live AI service. No claim of independent software engineering or production readiness is made.
