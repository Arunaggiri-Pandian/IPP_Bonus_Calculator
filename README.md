# Micron IPP Bonus Calculator

A Streamlit web application to estimate an employee's IPP (Incentive Pay Plan) bonus with transparency and ease. This tool provides two ways to input your financial data: manual entry or automatic extraction from payslip files using Google Gemini.

## Features

- **Interactive Web Interface:** A user-friendly interface built with Streamlit for easy input and clear results.
- **Manual & Automatic Input:** Choose between manually typing in your YTD (Year-to-Date) gross values or uploading your payslip files for automatic parsing.
- **AI-Powered Extraction:** Utilizes Google Gemini 2.5 Pro to automatically extract "YTD Total Gross" from various file types, including PDF, PNG, JPG, and more.
- **Fallback PDF Parsing:** If Gemini is unavailable or fails, the tool falls back to a local `pypdf`-based method for parsing PDF files.
- **Transparent Calculations:** Shows a detailed breakdown of the bonus calculation, so you can see exactly how the final number is derived.
- **Privacy-Focused:** All file processing is done in-memory. When auto-extraction is enabled, files are sent to your configured Gemini endpoint, but are not stored.

## How It Works

The bonus calculation is based on the following formula:

1.  **Calculate FY (Fiscal Year) Wages:**
    -   `Sep–Dec 2024 Earnings = (YTD Total Gross from final Dec 2024 payslip) - (YTD Total Gross from last Aug 2024 payslip)`
    -   `Total FY25 Wages = (Sep–Dec 2024 Earnings) + (YTD Total Gross from last Aug 2025 payslip)`

2.  **Calculate Bonus Payout:**
    -   `Bonus = Total FY25 Wages × Bonus Target % × Company Modifier (93.9%) × Individual Performance Modifier %`

## Getting Started

### Prerequisites

- Python 3.10 or higher
- A tool to create a virtual environment (like `venv` or `uv`)

### Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/Arunaggiri-Pandian/IPP_Bonus_Calculator.git
    cd IPP_Bonus_Calculator
    ```

2.  **Create and activate a virtual environment:**
    ```bash
    python -m venv .venv
    source .venv/bin/activate
    ```

3.  **Install the dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

## Usage

1.  **Run the Streamlit application:**
    ```bash
    ./scripts/run_streamlit.sh
    ```
    Or directly:
    ```bash
    streamlit run app/streamlit_app.py
    ```

2.  **Using the App:**
    -   **Manual Mode:** Enter your performance rating, bonus target, and the "YTD Total Gross" from the three required payslips into the input fields.
    -   **Auto-Extract Mode:** Toggle on "Auto-extract YTD via Gemini" in the sidebar and upload your payslip files (last pay period of Aug 2024, final Dec 2024, and last pay period of Aug 2025).

### Gemini Integration (Optional)

To use the automatic extraction feature, you need to have Google Gemini set up. The application uses the `google-genai` library and expects your environment to be authenticated.

You may need to set the following environment variables:

```bash
export GOOGLE_CLOUD_PROJECT='your-gcp-project-id'
export GOOGLE_CLOUD_LOCATION='your-gcp-location' # e.g., us-east4
export GOOGLE_GENAI_USE_VERTEXAI=TRUE
```

And you may need to authenticate your local environment:

```bash
gcloud auth application-default login
```

## Testing

To run the tests for the calculation logic, use the provided script:

```bash
./scripts/run_tests.sh
```

This will install `pytest` (if not already installed) and run the tests located in the `tests/` directory.

## Project Structure

```
.
├── app/                    # Main Streamlit application code
│   └── streamlit_app.py
├── ipp_agent/              # Core logic for the application
│   ├── calc.py             # Bonus calculation functions
│   ├── config.py           # Configuration variables
│   └── extract/            # Logic for extracting data from files
│       └── gemini_parser.py
├── scripts/                # Helper scripts
│   ├── run_streamlit.sh    # Script to run the app
│   └── run_tests.sh        # Script to run tests
├── tests/                  # Tests for the core logic
│   └── test_calc.py
├── requirements.txt        # Python dependencies
└── README.md               # This file
```

## Contributing

Contributions are welcome! Please feel free to submit a pull request.

<div align="center">

**Author: Arunaggiri Pandian Karunanidhi**

</div>