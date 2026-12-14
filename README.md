# ResearchIQ: Evidence-Driven AI Research Agent

**🚀 Live demo:** https://researchiq-evidence.streamlit.app/

ResearchIQ takes a research question, searches the web, writes a structured report and checks the report's key claims against passages from the sources.

## Features

- Web search using the Tavily API
- Report generation using GPT-OSS 20B on Groq
- Claim extraction from the generated report
- Passage retrieval for each claim using BM25 keyword ranking
- Four verdicts: Supported, Partially Supported, Contradicted, Insufficient Evidence
- Evidence passages and source links filled in by Python, not by the AI
- Support score dashboard built with Streamlit
- PDF and text report download

## How It Works

1. Search the web for 5 sources.
2. Split each page into small passages.
3. Generate a report from the most relevant passages.
4. Extract up to 8 claims from the report.
5. Find the best matching passages for each claim.
6. The AI judges each claim and picks a passage number.
7. Python adds the passage text and source link, and calculates the score.

**Support score:** supported claims count fully and partially supported claims count half.

## Tech Stack

Python, Streamlit, Groq API, Tavily Search API, ReportLab

## Project Structure

```
app.py                  Streamlit interface
app/config.py           Loads API keys
app/search.py           Web search
app/llm.py              Groq model calls
app/retrieval.py        Passage splitting and BM25 ranking
app/research.py         Research pipeline
app/verifier.py         Claim verification
app/pdf_generator.py    PDF export
```

## Setup

```bash
git clone https://github.com/PalakRajput-AI/evidence-driven-research-agent.git
cd evidence-driven-research-agent
python -m venv venv
venv\Scripts\activate          # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file in the project folder:

```
GROQ_API_KEY=your_groq_key
TAVILY_API_KEY=your_tavily_key
```

Run the app:

```bash
streamlit run app.py
```

## Limitations

- Verdicts are made by an AI model and can be too strict or too lenient.
- A "Supported" claim means a source says it, not that it is proven true.
- Results depend on the quality of the web sources found.
- Free API limits can make a run slow.

## Author

Palak Rajput