from pathlib import Path
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.worksheet.datavalidation import DataValidation
from quality.house_of_quality import MODULES, RELATIONSHIPS, VOICES

OUT=Path(r'C:\Users\lokes\Downloads\RBS\RBS_TQM_Teacher_Review_Workbook.xlsx')
wb=Workbook(); main=wb.active; main.title='Stakeholder & FMEA'; hoq=wb.create_sheet('House of Quality')
navy='17324D';teal='147D77';white='FFFFFF';pale='E8F3F1';amber='FFF1D6';input_yellow='FFF2CC';light='F2F5F7';gray='5B6670'
thin=Side(style='thin',color='D6DEE5')

def title(ws,text,last_col):
    ws.merge_cells(start_row=1,start_column=1,end_row=1,end_column=last_col)
    c=ws.cell(1,1,text);c.fill=PatternFill('solid',fgColor=navy);c.font=Font(name='Aptos Display',size=16,bold=True,color=white);c.alignment=Alignment(vertical='center',wrap_text=True);ws.row_dimensions[1].height=34;ws.sheet_view.showGridLines=False
def callout(ws,row,text,last_col,height=42,color=amber):
    ws.merge_cells(start_row=row,start_column=1,end_row=row,end_column=last_col)
    c=ws.cell(row,1,text);c.fill=PatternFill('solid',fgColor=color);c.font=Font(bold=True,color=navy);c.alignment=Alignment(wrap_text=True,vertical='center');ws.row_dimensions[row].height=height
def header(ws,row,last_col):
    for col in range(1,last_col+1):
        c=ws.cell(row,col);c.fill=PatternFill('solid',fgColor=teal);c.font=Font(bold=True,color=white);c.alignment=Alignment(horizontal='center',vertical='center',wrap_text=True);c.border=Border(bottom=Side(style='medium',color=navy))
    ws.row_dimensions[row].height=66

title(main,'RBS | Stakeholder Requirements, SRS, Process and FMEA',22)
callout(main,2,'One traceability worksheet: stakeholder voice → business process and process group → module/SRS → Poka-Yoke → linked FMEA rows. Validate each prompt against your project. Your team supplies S/O/D scores, actions, owners and evidence. RPN calculates only when all three scores are entered.',22,48)
main.merge_cells('A3:V3');main['A3']='Open the separate 12-voice House of Quality worksheet →';main['A3'].hyperlink="#'House of Quality'!A1";main['A3'].font=Font(color='0563C1',underline='single',bold=True);main['A3'].alignment=Alignment(vertical='center');main.row_dimensions[3].height=24
headers=['No.','Stakeholder / Actor and Voice','Stakeholder Requirement / VOC or VOE / VOS','Business Process / Activity','Process Group / ID','Final Module Allocation','Submodules / Functionalities','Software User Role','SRS / Functional Requirement','Key Database Entities','Controls / Poka-Yoke','FMEA ID','Potential Failure Mode (FMEA prompt)','Potential Effect','Potential Cause (team review)','Severity S (team input)','Occurrence O (team input)','Detection D (team input)','RPN = S×O×D','Recommended Action (team input)','Owner / Evidence / Review input','TQM KPI / Evidence']
for c,v in enumerate(headers,1):main.cell(4,c,v)
header(main,4,21)
rows=[
[1,'Customer / Guest (VOC)','Receive the exact items and quantities requested.','Select items → confirm order → kitchen handoff.','P01 Order capture','M01 Order Capture','Menu selection; order lines; order status.','customer','FR-01: accept valid menu items and positive quantities on an open order.','users; customers; orders; order_items; menu_items','Server validates item/quantity and uses current menu price.','Wrong item or quantity is captured.','Incorrect preparation, delay, remake or dissatisfied guest.','Ambiguous item/modifier, rushed entry or missed read-back.',None,None,None,None,None,None,'Order correction/remake rate; order-accuracy rating and response count.'],
[2,'Customer / Guest (VOC)','Receive a correct, itemized bill with configured tax.','Review order → calculate tax → issue bill.','P02 Billing','M02 Billing & Tax','Invoice calculation; GST setting; bill history.','customer / counter','FR-02: calculate invoice from saved order details and enabled tax setting.','orders; order_items; bills; settings_config.json','Empty-order guard; configured GST; atomic bill/order transaction.','Bill total or tax is incorrect.','Overcharge, undercharge, dispute or loss of trust.','Rounding/configuration error or calculation regression.',None,None,None,None,None,None,'Audited bill error rate; bills checked and corrections.'],
[3,'Customer / Guest (VOC)','Have a dependable way to rate a completed visit and report an issue.','Submit one post-bill rating and optional issue/comment.','P03 Customer feedback','M03 Customer Feedback','Ratings; issue category; order-linked feedback.','customer','FR-03: accept valid 1–5 ratings and one response per completed bill.','customer_feedback; bills; orders; customers','Rating validation; unique order association; linked-record scope.','Feedback is duplicated, unlinked or unavailable.','VOC trend is biased; issue cannot be followed up.','Retry/duplicate submission or incomplete order linkage.',None,None,None,None,None,None,'Issue rate; overall/order/bill/service ratings; response count.'],
[4,'Waiter / Front of House (VOE)','Enter customer requests quickly with correct items and quantities.','Create order → confirm items → submit to kitchen.','P01 Order capture','M01 Order Capture','Order builder; menu; open-order editing.','waiter','FR-04: create/update permitted open orders with validated item, quantity and price.','orders; order_items; menu_items','Server-side price lookup; positive quantity; order/item relationship validation.','Invalid quantity or stale/client-submitted price is accepted.','Incorrect bill, zero/incorrect value or preparation error.','Validation bypass or client value trusted.',None,None,None,None,None,None,'Invalid order lines; correction/rework per order.'],
[5,'Waiter / Front of House (VOE)','See order status and communicate changes without losing traceability.','Hand order to kitchen → update permitted status → communicate exception.','P04 Service handoff','M04 Order Lifecycle','Order state; handoff; permitted open-order changes.','waiter','FR-05: display current authorized order details and preserve state/history.','orders; order_items; bills','Billed/closed orders cannot be changed; checks item belongs to order.','An order changes after handoff or billing.','Kitchen mismatch, invoice mismatch or wasted food.','Unclear state transition or missing confirmation.',None,None,None,None,None,None,'Order corrections; remake reasons; status completeness.'],
[6,'Counter / Cashier (VOE)','Issue accurate invoices and recover safely from duplicate submits.','Confirm order → issue bill → review bill history.','P02 Billing','M02 Billing & Tax','Bill generation; tax configuration; billing history.','counter','FR-06: generate one itemized bill from the authoritative order and tax setting.','orders; order_items; bills; settings_config.json','Empty-order guard; transactional bill/order close; duplicate submit protection.','Retry creates a duplicate bill or the saved tax setting is ignored.','Duplicate charge, incorrect invoice or reconciliation issue.','Non-idempotent retry or stale/invalid configuration.',None,None,None,None,None,None,'First-time bill accuracy; duplicate/correction count.'],
[7,'Chef / Kitchen (VOE)','Receive readable tickets and dependable stock visibility.','Prepare order → record inventory use/restock → flag shortage.','P05 Kitchen inventory','M05 Inventory','Stock records; add/use/restock; low-stock view.','chef','FR-07: maintain valid inventory and reject deductions below zero.','kitchen_inventory; orders; menu_items','Validate positive use quantity; prevent negative stock.','Stock is reduced below zero or differs from actual count.','Shortage, waste or incorrect purchase decision.','Concurrent use, unrecorded receipt or missing reconciliation.',None,None,None,None,None,None,'Stock variance; shortages; remakes.'],
[8,'Manager (VOE / process owner)','Review customer/process issues and verify corrective action.','Review feedback/defects → assign action → check recurrence/evidence.','P06 Quality review and CAPA','M06 Quality & CAPA','Quality dashboard; bug tracker; supplier feedback review.','manager','FR-08: track root cause, correction, prevention, owner and verification.','customer_feedback; supplier_feedback; bug_tracker; bug_status_history','Closure requires root cause, corrective/preventive actions and verification; sample records excluded.','Defect closes without verified prevention or recurs.','Repeated customer/process failure; claimed fix is ineffective.','Closure evidence missing or cause is incorrectly identified.',None,None,None,None,None,None,'Verified CAPA coverage; recurrence; resolution-time sample.'],
[9,'Owner (management voice)','Set quality goals and review evidence of customer and process performance.','Review quality reports → approve priorities/resources → follow up.','P07 Management review','M07 Quality Reports','Reports; settings; management review.','owner','FR-09: present quality measures with source, period, count and denominator.','bills; customer_feedback; bug_tracker; error_logs','Label sample/demo data; separate measured results from assumptions.','Report mixes demo data or omits period/denominator.','False improvement claim or poor decision.','Filters/source provenance not shown.',None,None,None,None,None,None,'Approved CTQ trend; target status; action closure evidence.'],
[10,'Supplier (VOS)','Report partnership-process problems and see own follow-up.','Submit supplier feedback → manager reviews → respond/close.','P08 Supplier feedback','M08 Supplier Feedback','Topic ratings; comment; own status.','supplier','FR-10: link supplier input to the signed-in supplier and restrict records.','suppliers; supplier_feedback; users','Role and supplier-link scope; validate follow-up target exists.','Supplier feedback is assigned to the wrong supplier or not followed up.','Biased trend or unresolved delivery/communication obstacle.','Incorrect link, missing owner/date or inaccessible status.',None,None,None,None,None,None,'Response count; topic ratings; issue closure time.'],
[11,'Developer / Maintainer (technical voice)','Reproduce defects and verify fixes across web and desktop.','Investigate → change → test → release → review errors.','P09 Software quality','M09 Defect / CAPA / Reliability','Validation; tests; bug tracker; error logs.','developer','FR-11: record defect evidence and verify changes before closure/release.','bug_tracker; bug_status_history; error_logs','Automated regression tests; safe error handling; evidence before closure.','Unexpected exception or regression interrupts a critical workflow.','Lost transaction, outage or repeat defect.','Unhandled exception, incomplete test or partial database write.',None,None,None,None,None,None,'Escaped defects/release; regression evidence; recurrence.'],
[12,'System Administrator (governance voice)','Provision individual accounts and remove access when responsibilities change.','Create account → assign least privilege → reset/disable → review access.','P10 Account lifecycle','M10 Authentication & Account Administration','Login Accounts; role assignment; linked customer/supplier users.','admin','FR-12: allow only valid roles, hash credentials and revoke sessions after access changes.','users; customers; suppliers; error_logs','Admin-only access; CSRF checks; session version; last-admin/self-lockout guards.','Wrong role is assigned or inactive account retains access.','Unauthorized disclosure or staff lockout.','Identity confusion, stale session or no access review.',None,None,None,None,None,None,'Access review completion; inactive account removal; change evidence.'],
 ]
# Keep all 12 voices and add six additional process risks so the register covers
# the project's original 18 FMEA failure modes while ratings remain student-owned.
extra_risks=[
 (11,'FM01','Authenticate and revoke user sessions','P10 Account lifecycle','M10 Authentication & Account Administration','Login; role change; disable; session revocation','Disabled account or changed role retains an active session.','Unauthorized access to billing, customer or account data.','Session invalidation is incomplete or protected route checks are inconsistent.','Revoke sessions on role/status changes; verify across web and desktop routes.'),
 (11,'FM03','Store credentials and migrate user accounts','P10 Account lifecycle','M10 Authentication & Account Administration','Password hashing; credential migration; reset','Credential is stored/handled insecurely or account migration fails open.','Account compromise or user access disruption.','Hashing/configuration regression, legacy migration edge case or unsafe failure handling.','Verify stored hashes and migration/reset paths; test safe rollback and failure behavior.'),
 (3,'FM06','Maintain menu item and price','P01 Order capture','M01 Order Capture','Menu maintenance; price validation; order price snapshot','Negative, zero or stale menu price is saved or applied to an order.','Incorrect charge, margin loss or customer dispute.','Price validation is missing on an interface or historical price is not preserved.','Test price boundaries and both interfaces; verify order price snapshot and change audit.'),
 (5,'FM08','Issue bill for an order','P02 Billing','M02 Billing & Tax','Bill preconditions; order state; bill generation','An empty or invalid order generates a bill.','Invalid invoice, confusion and reconciliation error.','Missing precondition or stale order state reaches billing.','Test empty, cancelled and changed orders; keep guard on every billing path.'),
 (8,'FM17','Measure service time and issue resolution','P07 Management review','M07 Quality Reports','Event timestamps; period; denominator; metric definitions','Required process timestamps are missing or inconsistent.','Service delay and improvement cannot be measured reliably.','Events are not captured consistently or the measurement start/end is undefined.','Define event boundaries; show completeness, period and denominator with each measure.'),
 (11,'FM18','Back up and restore operational data','P10 Account lifecycle','M10 Authentication & Account Administration','Backup schedule; retention; restore verification','Backup is missing, corrupt or cannot be restored.','Prolonged outage or loss of order/account history.','No assigned backup owner, retention rule or tested restore procedure.','Assign owner and retention; complete a restore drill and record recovery evidence.'),
]
for src,fid,process,group,module,submodules,failure,effect,cause,control in extra_risks:
    extra=rows[src].copy();extra[3]=process;extra[4]=group;extra[5]=module;extra[6]=submodules;extra[10]=control;extra[11]=failure;extra[12]=effect;extra[13]=cause;rows.append(extra)
fmea_ids=['FM04','FM07','FM11','FM05','FM10','FM09','FM13','FM12','FM15','FM14','FM16','FM02']+[x[1] for x in extra_risks]
for r,(row,fmea_id) in enumerate(sorted(zip(rows,fmea_ids),key=lambda item:(item[0][4],item[1])),5):
    row=row.copy();row.insert(11,fmea_id)
    for c,v in enumerate(row,1):main.cell(r,c,v)
    main.cell(r,19,f'=IF(COUNT(P{r}:R{r})=3,P{r}*Q{r}*R{r},"")')
    for c in range(1,23):
        x=main.cell(r,c);x.fill=PatternFill('solid',fgColor=('FFFFFF' if (r-5)%2==0 else 'EEF3F5'));x.alignment=Alignment(wrap_text=True,vertical='top');x.border=Border(bottom=thin)
    for c in [16,17,18,20,21]:main.cell(r,c).fill=PatternFill('solid',fgColor=input_yellow)
    main.row_dimensions[r].height=112
main.freeze_panes='C5';main.auto_filter.ref='A4:V22'
col_widths=[7,28,42,39,20,25,34,22,49,42,47,12,38,37,38,14,16,16,16,42,35,42]
for i,w in enumerate(col_widths,1):main.column_dimensions[__import__('openpyxl').utils.get_column_letter(i)].width=w
main.conditional_formatting.add('S5:S22',ColorScaleRule(start_type='min',start_color='D9EAD3',mid_type='percentile',mid_value=50,mid_color='FFE599',end_type='max',end_color='E6B8AF'))
callout(main,24,'FMEA input guidance: S=impact severity, O=likelihood/frequency, D=chance of failing to detect before impact. Rate each 1–10 with your team and evidence; higher D means harder to detect. Enter 0 in HOQ when there is no relationship. Do not copy placeholder ratings as observed data.',22,54)
main.merge_cells('A25:V25');main['A25']='Source basis: RBS repository README.md, docs/CTQ.md, docs/SIPOC.md, docs/FMEA.md, database/schema.sql and application modules. The 18 process-level failure modes are review prompts; add your observations, owners, actions and evidence.';main['A25'].alignment=Alignment(wrap_text=True,vertical='center');main['A25'].font=Font(italic=True,color=gray);main.row_dimensions[25].height=42
main['A26']='Workbook map: ';main['A26'].hyperlink="#'House of Quality'!A1";main['A26'].font=Font(color='0563C1',underline='single')

title(hoq,'House of Quality | 12 Stakeholder Voices to RBS Technical Modules',14)
callout(hoq,2,'Draft project-mapping ratings are prefilled so you can see how the HOQ works. They are reasoned starting points from RBS requirements and module allocation, not survey results. Validate importance and every module link with stakeholder interviews, customer/supplier feedback and project evidence; then revise the yellow cells. Relationship weights: 9 strong, 3 medium, 1 weak, 0 none.',14,64)
hoq.merge_cells('A3:N3');hoq['A3']='← Back to the combined Stakeholder & FMEA worksheet';hoq['A3'].hyperlink="#'Stakeholder & FMEA'!A1";hoq['A3'].font=Font(color='0563C1',underline='single',bold=True);hoq.row_dimensions[3].height=23
modules=[name for _module_id,name in MODULES]
hh=['ID','Stakeholder voice / WHAT','Draft importance (1–5)',*modules,'Draft basis / evidence to collect']
for c,v in enumerate(hh,1):hoq.cell(4,c,v)
header(hoq,4,14)
for r,voice in enumerate(VOICES,5):
    ident=voice['id'];what=voice['voice']
    hoq.cell(r,1,ident);hoq.cell(r,2,what);hoq.cell(r,3,voice['importance'])
    for c,score in enumerate(RELATIONSHIPS[ident],4):hoq.cell(r,c,score)
    hoq.cell(r,14,voice['evidence'])
    for c in range(1,15):
        x=hoq.cell(r,c);x.fill=PatternFill('solid',fgColor=('FFFFFF' if r%2 else 'EEF3F5'));x.alignment=Alignment(wrap_text=True,vertical='center');x.border=Border(bottom=thin)
    hoq.cell(r,3).fill=PatternFill('solid',fgColor=input_yellow)
    for c in range(4,14):hoq.cell(r,c).fill=PatternFill('solid',fgColor=input_yellow)
    hoq.cell(r,14).fill=PatternFill('solid',fgColor=pale)
    hoq.row_dimensions[r].height=68
hoq.cell(18,1,'Weighted module priority')
for c in range(4,14):
    col=__import__('openpyxl').utils.get_column_letter(c)
    hoq.cell(18,c,f'=IF(AND(COUNT($C$5:$C$16)=12,COUNT({col}$5:{col}$16)=12),SUMPRODUCT($C$5:$C$16,{col}$5:{col}$16),"")')
hoq.cell(19,1,'Priority share')
for c in range(4,14):
    col=__import__('openpyxl').utils.get_column_letter(c)
    hoq.cell(19,c,f'=IF(AND(COUNT($D$18:$M$18)=10,SUM($D$18:$M$18)>0),{col}18/SUM($D$18:$M$18),"")');hoq.cell(19,c).number_format='0.0%'
for r in [18,19]:
    for c in range(1,15):hoq.cell(r,c).fill=PatternFill('solid',fgColor=pale);hoq.cell(r,c).font=Font(bold=True,color=navy);hoq.cell(r,c).alignment=Alignment(wrap_text=True,vertical='center')
    hoq.row_dimensions[r].height=34
callout(hoq,21,'How to validate: gather guest order/billing/service feedback, supplier feedback, staff walkthroughs, defect/CAPA records and owner priorities. Rerate from that evidence; if you use consensus without data, label it a team estimate. Weighted priorities are Σ(importance × relationship). They rank technical focus only and do not prove quality performance.',14,54,color=pale)
importance_validation=DataValidation(type='list',formula1='"1,2,3,4,5"',allow_blank=False);importance_validation.error='Choose an importance rating from 1 to 5.';importance_validation.errorTitle='Invalid importance';importance_validation.prompt='Use stakeholder evidence or documented team judgment.';importance_validation.promptTitle='Draft importance';hoq.add_data_validation(importance_validation);importance_validation.add('C5:C16')
relationship_validation=DataValidation(type='list',formula1='"0,1,3,9"',allow_blank=False);relationship_validation.error='Choose 0, 1, 3, or 9.';relationship_validation.errorTitle='Invalid relationship';relationship_validation.prompt='9 strong · 3 medium · 1 weak · 0 none.';relationship_validation.promptTitle='Relationship weight';hoq.add_data_validation(relationship_validation);relationship_validation.add('D5:M16')
hoq.conditional_formatting.add('C5:C16',ColorScaleRule(start_type='min',start_color='D9EAD3',mid_type='percentile',mid_value=50,mid_color='FFE599',end_type='max',end_color='E6B8AF'))
hoq.conditional_formatting.add('D5:M16',ColorScaleRule(start_type='min',start_color='F3F4F6',mid_type='num',mid_value=3,mid_color='FFE599',end_type='max',end_color='93C47D'))
hoq.freeze_panes='D5';hoq.auto_filter.ref='A4:N16'
for i,w in enumerate([10,55,23]+[22]*10+[62],1):hoq.column_dimensions[__import__('openpyxl').utils.get_column_letter(i)].width=w
for ws in wb.worksheets:
    ws.sheet_view.showGridLines=False;ws.sheet_view.zoomScale=75;ws.sheet_properties.pageSetUpPr.fitToPage=True;ws.page_setup.fitToWidth=1;ws.page_setup.fitToHeight=0;ws.page_setup.orientation='landscape'
wb.active=0;wb.calculation.fullCalcOnLoad=True;wb.calculation.forceFullCalc=True;wb.calculation.calcMode='auto';wb.save(OUT)

check=load_workbook(OUT,data_only=False)
assert check.sheetnames==['Stakeholder & FMEA','House of Quality']
assert check['Stakeholder & FMEA'].max_row==26 and check['Stakeholder & FMEA'].max_column==22
assert check['Stakeholder & FMEA']['S5'].value=='=IF(COUNT(P5:R5)=3,P5*Q5*R5,"")'
assert check['House of Quality'].max_row==21 and check['House of Quality'].max_column==14 and check['House of Quality']['D18'].value.startswith('=IF(AND(COUNT(')
assert len(set(check['Stakeholder & FMEA'].cell(r,12).value for r in range(5,23)))==18
assert all(check['Stakeholder & FMEA'].cell(r,c).value is None for r in range(5,23) for c in (16,17,18,20,21))
assert all(check['House of Quality'].cell(r,3).value in range(1,6) for r in range(5,17))
assert all(check['House of Quality'].cell(r,c).value in (0,1,3,9) for r in range(5,17) for c in range(4,14))
assert all(check['House of Quality'].cell(r,c).value is None for r in range(5,17) for c in (16,17,18,20,21))
print(f'Built {OUT}; sheets={check.sheetnames}; 12 voices, 18 linked process/FMEA prompts; HOQ draft matrix populated; FMEA score/action inputs remain blank.')

