# SauceDemo Test Automation Framework

## Setup
1. Install Python and Google Chrome.
2. Open a terminal in `SOURCE_CODE`.
3. Install dependencies: `python -m pip install -r requirements.txt`.

## Run the automated tests and execution reports
Run `python run_project.py` from `SOURCE_CODE`. This executes Pytest using the configured four parallel workers and rerun settings, then creates the HTML report, JUnit XML, Excel execution results, and a Word Test Summary Report using the actual results.

## Generate project documentation
Run `python generate_documents.py` from `SOURCE_CODE`. It creates the 50 test cases in the professor's Field / Description DOCX format and an Excel workbook, plus the User Manual, Technical Documentation, blank Defect Report template, and PowerPoint presentation. The defect template is intentionally blank; do not invent defects.

## Output folders
All generated materials are placed in folders beside `SOURCE_CODE`: `TEST_CASES`, `TEST_REPORTS`, `DOCUMENTATION`, `BUG_REPORTS`, `PRESENTATION`, and `SCREENSHOTS`.

## Notes
- The test case catalog contains 50 documented cases. Review it whenever the test code changes.
- Actual results and defect records must be based on real execution and observed evidence.
- A test collection error is not an executed failed test case.
