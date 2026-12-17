from pathlib import Path
from datetime import datetime
import subprocess, sys, xml.etree.ElementTree as ET
from docx import Document
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

SOURCE=Path(__file__).resolve().parent
PROJECT=SOURCE.parent
REPORTS=PROJECT/'TEST_REPORTS'; DOCS=PROJECT/'DOCUMENTATION'
JUNIT=REPORTS/'junit-results.xml'
BUGS=PROJECT/'BUG_REPORTS'
BUG_WORKBOOK=BUGS/'Bug_Report.xlsx'
SCREENSHOTS=PROJECT/'SCREENSHOTS'

def parse_junit(path):
    outcomes=[]
    
    if not path.exists(): return outcomes, {'passed':0,'failed':0,'errors':0,'skipped':0,'executed':0,'total':0}
    
    root=ET.parse(path).getroot()
    
    for tc in root.iter('testcase'):
        failure=tc.find('failure'); error=tc.find('error'); skipped=tc.find('skipped')
        if failure is not None: status='FAILED'; detail=((failure.get('message') or '') + '\\n' + (failure.text or '')).strip()
        elif error is not None: status='ERROR'; detail=((error.get('message') or '') + '\\n' + (error.text or '')).strip()
        elif skipped is not None: status='SKIPPED'; detail=skipped.get('message') or (skipped.text or '').strip()
        else: status='PASSED'; detail=''
        outcomes.append({'module':tc.get('classname','').split('.')[-1],'test':tc.get('name',''),'duration':float(tc.get('time',0) or 0),'status':status,'detail':detail[:1500]})
    
    c={'passed':0,'failed':0,'errors':0,'skipped':0,'executed':0,'total':len(outcomes)}
    
    for x in outcomes:
        if x['status']=='PASSED': c['passed']+=1
        elif x['status']=='FAILED': c['failed']+=1
        elif x['status']=='ERROR': c['errors']+=1
        else: c['skipped']+=1
    c['executed']=c['passed']+c['failed']+c['errors']
    return outcomes,c


def update_bug_log(results, stamp):
    """Record real failed/error test executions from JUnit in the existing defect workbook."""
    failed = [x for x in results if x['status'] in ('FAILED', 'ERROR')]
    if not failed:
        print('No failed/error test cases: Bug_Report.xlsx was left unchanged.')
        return

    BUGS.mkdir(parents=True, exist_ok=True)
    headers = [
        'Defect ID', 'Module', 'Title / Description', 'Steps to Reproduce',
        'Expected Result', 'Actual Result', 'Severity', 'Priority',
        'Evidence / Screenshot', 'Status', 'Date Reported'
    ]

    if BUG_WORKBOOK.exists():
        book = load_workbook(BUG_WORKBOOK)
        sheet = book['Defect Log'] if 'Defect Log' in book.sheetnames else book.active
        if sheet.max_row < 1 or [sheet.cell(1, c).value for c in range(1, 12)] != headers:
            raise ValueError('Bug_Report.xlsx does not have the expected 11-column Defect Log header. It was not modified.')
    else:
        book = Workbook()
        sheet = book.active
        sheet.title = 'Defect Log'
        sheet.append(headers)

    for item in failed:
        module = item['module']
        test_name = item['test']
        detail = item['detail']
        title = f"Automated test failure: {test_name}"

        # Match evidence by the test function name; don't invent a screenshot path.
        function_name = test_name.split('[', 1)[0]
        matches = sorted(SCREENSHOTS.glob(f'*{function_name}*.png')) if SCREENSHOTS.exists() else []
        evidence = str(matches[-1]) if matches else 'No matching screenshot file found'

        if 'TimeoutException' in detail:
            actual = (
                'Selenium raised TimeoutException while waiting for the expected '
                'checkout error-message element. The JUnit log does not establish '
                'the page state after the timeout.'
            )
            expected = (
                'The checkout form should display the validation message specified '
                'by this parameterized test case.'
            )
        else:
            actual = (detail[:1200] or 'Test execution failed; inspect the JUnit details.')
            expected = 'The test should complete with its configured expected result.'

        steps = (
            f"Run pytest for {module}.{test_name}. "
            "The recorded failure occurred during this test execution; "
            "see the JUnit failure details for the failing operation."
        )
        values = [
            None, module, title, steps, expected, actual,
            'To be assessed', 'To be assessed', evidence,
            'Needs investigation - not a confirmed application defect', stamp
        ]

        # Update an existing automatic entry for the same test; otherwise use a blank row.
        target_row = None
        for r in range(2, sheet.max_row + 1):
            if sheet.cell(r, 2).value == module and sheet.cell(r, 3).value == title:
                target_row = r
                break
        if target_row is None:
            for r in range(2, sheet.max_row + 1):
                if all(sheet.cell(r, c).value in (None, '') for c in range(1, 12)):
                    target_row = r
                    break
        if target_row is None:
            target_row = sheet.max_row + 1

        existing_id = sheet.cell(target_row, 1).value
        values[0] = existing_id or f"AUTO-{target_row - 1:03d}"
        for col, value in enumerate(values, start=1):
            sheet.cell(target_row, col).value = value
            sheet.cell(target_row, col).alignment = Alignment(wrap_text=True, vertical='top')

    sheet.freeze_panes = 'A2'
    sheet.auto_filter.ref = sheet.dimensions
    book.save(BUG_WORKBOOK)
    print(f'Bug log updated from actual JUnit failures: {BUG_WORKBOOK}')


def main():
    REPORTS.mkdir(parents=True,exist_ok=True); DOCS.mkdir(parents=True,exist_ok=True)
    if JUNIT.exists(): JUNIT.unlink()
    cmd=[sys.executable,'-m','pytest',f'--junitxml={JUNIT.as_posix()}']
    print('Running:', ' '.join(cmd), flush=True)
    run=subprocess.run(cmd,cwd=SOURCE)
    results,c=parse_junit(JUNIT)
    stamp=datetime.now().astimezone().strftime('%Y-%m-%d %H:%M:%S %Z')
    update_bug_log(results, stamp)
    rate=(c['passed']/c['executed']*100) if c['executed'] else 0.0
    # Excel results
    wb=Workbook(); s=wb.active; s.title='Summary'
    for row in [['Metric','Result'],['Generated',stamp],['Total recorded',c['total']],['Passed',c['passed']],['Failed',c['failed']],['Errors',c['errors']],['Skipped',c['skipped']],['Executed (pass+fail+error)',c['executed']],['Pass rate',f'{rate:.2f}%']]: s.append(row)
    for cell in s[1]: cell.font=Font(bold=True,color='FFFFFF'); cell.fill=PatternFill('solid',fgColor='1F4E78')
    s.column_dimensions['A'].width=32; s.column_dimensions['B'].width=36
    t=wb.create_sheet('Individual Results'); t.append(['Module','Test Case','Duration (s)','Status','Details'])
    for x in results: t.append([x['module'],x['test'],round(x['duration'],3),x['status'],x['detail']])
    for cell in t[1]: cell.font=Font(bold=True,color='FFFFFF'); cell.fill=PatternFill('solid',fgColor='1F4E78')
    for i,w in enumerate([24,50,16,14,80],1): t.column_dimensions[get_column_letter(i)].width=w
    t.freeze_panes='A2'; t.auto_filter.ref=t.dimensions
    for row in t.iter_rows(min_row=2):
        for cell in row: cell.alignment=Alignment(wrap_text=True,vertical='top')
    wb.save(REPORTS/'test_execution_results.xlsx')
    
    # Word summary
    d=Document(); d.add_heading('SauceDemo Test Summary Report',0)
    d.add_paragraph(f'Generated: {stamp}')
    d.add_heading('Execution Summary',1)
    tb=d.add_table(rows=1,cols=2); tb.style='Light Shading Accent 1'; tb.rows[0].cells[0].text='Metric'; tb.rows[0].cells[1].text='Actual Result'
    
    for a,b in [('Total recorded tests',c['total']),('Passed tests',c['passed']),('Failed tests',c['failed']),('Error/collection outcomes',c['errors']),('Skipped tests',c['skipped']),('Executed tests (passed + failed + errors)',c['executed']),('Pass rate',f'{rate:.2f}%')]:
        cells=tb.add_row().cells; cells[0].text=str(a); cells[1].text=str(b)
    d.add_heading('Pass Rate Formula',1); d.add_paragraph('Pass Rate = (Passed Tests / Executed Tests) × 100')
    d.add_paragraph(f'Pass Rate = ({c["passed"]} / {c["executed"]}) × 100 = {rate:.2f}%')
    d.add_paragraph('Executed tests include passed, failed, and test errors. Skipped tests are excluded. Collection errors should be reviewed separately; if no test cases were collected, the pass rate is reported as 0.00% and should not be interpreted as a successful test run.')
    d.add_heading('Execution Details',1)
    
    if results:
        tb=d.add_table(rows=1,cols=4); tb.style='Light Shading Accent 1'
        for cell,val in zip(tb.rows[0].cells,['Module','Test','Status','Duration (s)']): cell.text=val
        for x in results:
            cells=tb.add_row().cells
            for cell,val in zip(cells,[x['module'],x['test'],x['status'],f'{x["duration"]:.3f}']): cell.text=str(val)
    
    else: d.add_paragraph('No individual test cases were recorded. Review the Pytest console output for collection or configuration errors.')
    d.add_heading('Recommendations',1)
    d.add_paragraph('Review every failed or errored test, retain screenshot evidence where available, and rerun the suite after addressing confirmed issues. Report defects only when they are reproducible and supported by evidence.')
    d.save(DOCS/'Test_Summary_Report.docx')
    print('\n=== TEST EXECUTION SUMMARY ===')
    
    for k in ['total','passed','failed','errors','skipped','executed']: print(f'{k.title()}: {c[k]}')
    print(f'Pass rate: {rate:.2f}%')
    print(f'HTML report: {REPORTS / "testreport.html"}')
    print(f'Excel results: {REPORTS / "test_execution_results.xlsx"}')
    print(f'Word summary: {DOCS / "Test_Summary_Report.docx"}')
    return run.returncode

if __name__=='__main__': raise SystemExit(main())
