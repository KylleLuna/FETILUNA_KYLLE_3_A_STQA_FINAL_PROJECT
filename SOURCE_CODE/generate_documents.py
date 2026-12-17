from pathlib import Path
import json
from datetime import datetime
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from pptx import Presentation
from pptx.util import Inches as PInches, Pt as PPt

ROOT=Path(__file__).resolve().parent
PROJECT=ROOT.parent
DOCS=PROJECT/'DOCUMENTATION'; CASES=PROJECT/'TEST_CASES'; BUGS=PROJECT/'BUG_REPORTS'; REPORTS=PROJECT/'TEST_REPORTS'; PRESENT=PROJECT/'PRESENTATION'
for folder in (DOCS,CASES,BUGS,REPORTS,PRESENT): folder.mkdir(parents=True,exist_ok=True)
catalog=json.loads((ROOT/'test_case_catalog.json').read_text(encoding='utf-8'))

def set_cell_shading(cell, fill):
    shd=OxmlElement('w:shd'); shd.set(qn('w:fill'),fill); cell._tc.get_or_add_tcPr().append(shd)

def base_doc(title):
    d=Document(); s=d.sections[0]; s.top_margin=Inches(.55); s.bottom_margin=Inches(.55); s.left_margin=Inches(.65); s.right_margin=Inches(.65)
    d.styles['Normal'].font.name='Arial'; d.styles['Normal'].font.size=Pt(9)
    p=d.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    r=p.add_run(title); r.bold=True; r.font.size=Pt(16); r.font.color.rgb=RGBColor(31,78,121)
    return d

# Test cases DOCX: each case has the professor's exact two-column Field / Description layout.
d=base_doc('SAUCEDEMO – DOCUMENTED TEST CASES')
d.add_paragraph(f'{len(catalog)} documented test cases across six modules.')
fields=[('Test Case ID','test_case_id'),('Module','module'),('Test Scenario','scenario'),('Preconditions','preconditions'),('Test Data','test_data'),('Test Steps','steps'),('Expected Result','expected_result'),('Actual Result','actual_result'),('Status','status'),('Remarks','remarks')]
for idx,case in enumerate(catalog,1):
    p=d.add_paragraph(); p.paragraph_format.space_before=Pt(7); rr=p.add_run(f'TEST CASE {idx:02d}'); rr.bold=True; rr.font.size=Pt(10); rr.font.color.rgb=RGBColor(31,78,121)
    t=d.add_table(rows=1,cols=2); t.style='Table Grid'; t.alignment=WD_TABLE_ALIGNMENT.CENTER
    t.cell(0,0).text='Field'; t.cell(0,1).text='Description'
    for c in t.rows[0].cells:
        set_cell_shading(c,'D9E2F3')
        for r in c.paragraphs[0].runs: r.bold=True
    for label,key in fields:
        cells=t.add_row().cells; cells[0].text=label
        val=case.get(key,'')
        if key=='actual_result': val='To be filled after execution'
        if key=='status': val='PASS / FAIL / SKIPPED (complete after execution)'
        if key=='remarks' and not val: val='Attach screenshot if necessary'
        cells[1].text=str(val or '')
        for c in cells:
            c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for para in c.paragraphs:
                para.paragraph_format.space_after=Pt(1)
                for run in para.runs: run.font.name='Arial'; run.font.size=Pt(8.5)
        for run in cells[0].paragraphs[0].runs: run.bold=True
d.save(CASES/'Test_Cases.docx')

# Test cases XLSX
w=Workbook(); ws=w.active; ws.title='Test Cases'
headers=['Test Case ID','Module','Test Scenario','Preconditions','Test Data','Test Steps','Expected Result','Actual Result','Status','Remarks']; ws.append(headers)
for c in catalog: ws.append([c.get(k,'') for k in ['test_case_id','module','scenario','preconditions','test_data','steps','expected_result','actual_result','status','remarks']])
for cell in ws[1]: cell.font=Font(bold=True,color='FFFFFF'); cell.fill=PatternFill('solid',fgColor='1F4E78'); cell.alignment=Alignment(wrap_text=True)
widths=[20,14,34,36,30,42,42,30,18,30]
for i,width in enumerate(widths,1): ws.column_dimensions[get_column_letter(i)].width=width
for row in ws.iter_rows(min_row=2):
    for cell in row: cell.alignment=Alignment(wrap_text=True,vertical='top')
ws.freeze_panes='A2'; ws.auto_filter.ref=ws.dimensions
w.save(CASES/'Test_Cases.xlsx')

# User manual
u=base_doc('SAUCEDEMO AUTOMATION FRAMEWORK – USER MANUAL')
u.add_heading('1. Purpose',1); u.add_paragraph('This manual explains how to install, configure, execute, and locate the outputs of the SauceDemo Selenium and Pytest automation framework.')
u.add_heading('2. Prerequisites',1)
for x in ['Python 3 installed and available on PATH.','Google Chrome installed.','Internet connection to access https://www.saucedemo.com/.','Project ZIP extracted to a writable folder.']: u.add_paragraph(x,style='List Bullet')
u.add_heading('3. Installation',1)
for x in ['Extract the submitted project folder.','Open a terminal in SOURCE_CODE.','Install dependencies with: python -m pip install -r requirements.txt','Confirm Chrome is installed and can be launched by Selenium WebDriver.']: u.add_paragraph(x,style='List Number')
u.add_heading('4. Execute automated tests',1); u.add_paragraph('From the SOURCE_CODE directory, run: python run_project.py. The runner invokes Pytest using the project configuration, creates a JUnit XML result file, and then builds the execution summary documents from the recorded results.')
u.add_heading('5. Generate or regenerate project documents',1); u.add_paragraph('Run python generate_documents.py from SOURCE_CODE to regenerate the test-case DOCX/XLSX, user manual, technical documentation, defect-report workbook (created only if it does not exist), and presentation. After tests run, run_project.py reads JUnit XML and adds actual failed/error test executions to the existing defect log as investigation records.')
u.add_heading('6. Output locations',1)
for x in ['TEST_REPORTS/testreport.html – Pytest HTML report.','TEST_REPORTS/junit-results.xml – machine-readable execution results.','TEST_REPORTS/test_execution_results.xlsx – individual execution outcomes.','DOCUMENTATION/Test_Summary_Report.docx – execution summary and pass rate.','TEST_CASES/Test_Cases.docx and Test_Cases.xlsx – documented test cases.','BUG_REPORTS/Bug_Report.xlsx – defect recording template.','SCREENSHOTS/ – screenshots captured for failed test calls.']: u.add_paragraph(x,style='List Bullet')
u.add_heading('7. Troubleshooting',1)
for x in ['If imports fail, ensure the terminal working directory is SOURCE_CODE.','If browser startup fails, check Chrome installation and Selenium/Chrome compatibility.','If the HTML report is not created, check that the top-level TEST_REPORTS folder exists and dependencies installed correctly.','A collection error means tests did not execute; review the traceback rather than treating it as a failed test case.']: u.add_paragraph(x,style='List Bullet')
u.save(DOCS/'User_Manual.docx')

# Technical documentation
tech=base_doc('SAUCEDEMO AUTOMATION FRAMEWORK – TECHNICAL DOCUMENTATION')
tech.add_heading('1. Framework Overview',1); tech.add_paragraph('The project automates functional tests of the SauceDemo web application using Python, Selenium WebDriver, and Pytest. It uses the Page Object Model (POM) to separate page interactions from test assertions.')
tech.add_heading('2. Architecture and folder responsibilities',1)
for x in ['config/: application URL and test-account configuration.','pages/: page-object classes for login, inventory, cart, checkout, overview, and order completion.','tests/: Pytest test modules for Login, Inventory, Cart, Checkout, Order, and Logout.','utilities/: reusable helper functions.','conftest.py: shared browser fixtures and failure screenshot hook.','pytest.ini: test discovery, Python path, parallel execution, reruns, and HTML report options.','run_project.py: orchestrates test execution and generates execution result documents.','generate_documents.py: generates static project documentation and creates the defect-log template only when missing.']: tech.add_paragraph(x,style='List Bullet')
tech.add_heading('3. Page Object Model',1); tech.add_paragraph('Each page class encapsulates its page-specific locators and actions. Tests instantiate page objects and call their methods, keeping test intent readable and reducing duplicated browser interaction code.')
tech.add_heading('4. Pytest fixtures and hooks',1); tech.add_paragraph('The driver fixture creates and closes a Chrome WebDriver session. The logged_in_driver fixture opens SauceDemo and signs in using configured credentials. The pytest_runtest_makereport hook captures a screenshot when a test call fails.')
tech.add_heading('5. Execution and reporting',1); tech.add_paragraph('run_project.py launches Pytest with JUnit XML output. It parses each testcase outcome into passed, failed, error, or skipped, updates the existing Bug_Report.xlsx with actual failed/error executions as investigation records, then creates an Excel detail report and a Word test execution summary. Pass rate is calculated as passed divided by passed plus failed and errors, multiplied by 100. Skipped cases are excluded from the executed-test denominator. generate_documents.py does not import JUnit results, preventing duplicate bug-log entries.')
tech.add_heading('6. Limitations and maintenance',1); tech.add_paragraph('The generated documents describe the supplied project structure and test-case catalog. Update the catalog when test scenarios change. Defects must be recorded only when supported by reproducible observations and evidence. Review all generated results after each run.')
tech.save(DOCS/'Technical_Documentation.docx')

# Defect report workbook:
# Create the template only when it does not exist. Do not import JUnit results here:
# run_project.py is the single source of truth for recording actual failed/error
# executions. Keeping result-import logic there prevents duplicate entries.
bug_file = BUGS / 'Bug_Report.xlsx'
bug_headers = [
    'Defect ID', 'Module', 'Title / Description',
    'Steps to Reproduce', 'Expected Result',
    'Actual Result', 'Severity', 'Priority',
    'Evidence / Screenshot', 'Status', 'Date Reported'
]

if not bug_file.exists():
    bw = Workbook()
    bs = bw.active
    bs.title = 'Defect Log'
    bs.append(bug_headers)
    for cell in bs[1]:
        cell.font = Font(bold=True, color='FFFFFF')
        cell.fill = PatternFill('solid', fgColor='1F4E78')
        cell.alignment = Alignment(wrap_text=True, vertical='center')
    widths = [16, 22, 42, 48, 42, 48, 18, 20, 42, 38, 20]
    for index, width in enumerate(widths, start=1):
        bs.column_dimensions[get_column_letter(index)].width = width
    bs.freeze_panes = 'A2'
    bs.auto_filter.ref = bs.dimensions
    bw.save(bug_file)
else:
    print('Existing Bug_Report.xlsx preserved; run_project.py updates it from JUnit failures.')

# Presentation starter deck
prs=Presentation(); prs.slide_width=PInches(13.333); prs.slide_height=PInches(7.5)
def slide(title, bullets=None, subtitle=None):
    layout=prs.slide_layouts[0] if subtitle is not None else prs.slide_layouts[1]
    s=prs.slides.add_slide(layout); s.shapes.title.text=title
    if subtitle is not None:
        s.placeholders[1].text=subtitle
    elif bullets:
        tf=s.placeholders[1].text_frame; tf.clear()
        for i,b in enumerate(bullets):
            p=tf.paragraphs[0] if i==0 else tf.add_paragraph(); p.text=b; p.level=0; p.font.size=PPt(22)
    return s
slide('SauceDemo Web Application Test Automation Framework','' if False else None,'Using Selenium WebDriver and Pytest')
slide('Project Overview',['Automates functional testing of the SauceDemo web application.','Uses Python, Selenium WebDriver, Pytest, and Page Object Model.'])
slide('Project Objectives',['Automate core user workflows.','Validate expected behavior and input handling.','Produce repeatable execution evidence and reports.'])
slide('Tools and Technologies',['Python','Selenium WebDriver','Pytest and pytest-html','Chrome','python-docx and openpyxl for documentation outputs'])
slide('Framework Architecture',['config/: application settings','pages/: Page Object Model classes','tests/: six functional test modules','conftest.py: fixtures and screenshot hook','run_project.py: execution and result reporting'])
slide('Test Coverage',['Login: 8 documented cases','Inventory: 13 documented cases','Cart: 8 documented cases','Checkout: 8 documented cases','Order: 11 documented cases','Logout: 2 documented cases','Total: 50 documented cases'])
slide('Test Execution Results',['Insert the verified counts from TEST_REPORTS after running the suite.','Do not present planned case counts as execution results.'])
slide('Defect Reporting',['Record reproducible issues only.','Include steps, expected and actual results, severity, and evidence.','If no defects are confirmed, state that honestly.'])
slide('Demonstration',['Show the framework setup.','Run python run_project.py.','Open the HTML report and generated Word/Excel summaries.'])
slide('Conclusion and Recommendations',['Summarize verified test outcomes.','Discuss limitations and any reproducible defects.','Recommend future test coverage improvements.'])
slide('Questions and Answers',['Thank you.'])
prs.save(PRESENT/'SauceDemo_Project_Presentation.pptx')
print('Generated project documents in',PROJECT)
