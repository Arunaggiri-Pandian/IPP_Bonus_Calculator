# Micron IPP Bonus Calculator (ipp_agent)

This app estimates an employee’s IPP bonus for the current year using:
- Performance Rating (with a custom 100–120 slider for "Meets Expectations")
- Bonus Target %
- Three YTD "Total Gross" values:
  - Last pay period of **Aug 2024**
  - **Final** payslip of **Dec 2024**
  - Last pay period of **Aug 2025**

## Formula
**Step A — FY Wages**  
- `Sep–Dec 2024 = (Dec 2024 YTD) - (Aug 2024 YTD)`  
- `Total FY25 Wages = (Sep–Dec 2024) + (Aug 2025 YTD)`

**Step B — Bonus Payout**  
- `Bonus = Total FY25 Wages × Bonus Target% × 93.9% × Individual Modifier%`

## Run Locally
```bash
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt    # or: uv sync

# Optional (for Gemini parsing)
export GOOGLE_CLOUD_PROJECT=your-project-id
export GOOGLE_CLOUD_LOCATION=us-east4
export GOOGLE_GENAI_USE_VERTEXAI=TRUE
#gcloud auth application-default login   # if needed for ADC

./scripts/run_streamlit.sh   # or: streamlit run app/streamlit_app.py