import openpyxl
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from datetime import datetime

wb = Workbook()

# ============================================================
# Common Styles
# ============================================================
header_font = Font(bold=True, size=11, color="FFFFFF")
header_fill = PatternFill(start_color="2F5496", end_color="2F5496", fill_type="solid")
title_font = Font(bold=True, size=14, color="2F5496")
subtitle_font = Font(italic=True, size=10, color="555555")
section_font = Font(bold=True, size=12, color="2F5496")
thin_border = Border(
    left=Side(style='thin'), right=Side(style='thin'),
    top=Side(style='thin'), bottom=Side(style='thin')
)

# RAG Colors
green_fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
amber_fill = PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid")
red_fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")

green_font = Font(bold=True, color="006100")
amber_font = Font(bold=True, color="9C5700")
red_font = Font(bold=True, color="9C0006")


# ============================================================
# SHEET 1: Project Tracker (Original)
# ============================================================
ws1 = wb.active
ws1.title = "Project Tracker"

ws1['A1'] = "mindZvue  |  Engagement Lead — Project Tracker"
ws1['A1'].font = title_font
ws1['A2'] = "Role: Operational bridge — logistics, governance, risk mitigation, reporting."
ws1['A2'].font = subtitle_font
ws1['A3'] = "MY RESPONSIBILITIES: Resource Readiness · Health Check-ins · KT Governance · Timesheet Compliance · Leave & Backup Mgmt · Risk Radar · Client Interface (Ops) · Onboarding/Offboarding"
ws1['A3'].font = subtitle_font

headers = ["#", "Project ID", "Project Name", "Client Lead", "Team Members",
           "Resource Status", "Current Risk / Issue", "Action Taken",
           "Timesheet Status", "Leave / Backup Status", "Overall Health", "Reporting ☑️", "Notes"]

for col, header in enumerate(headers, 1):
    cell = ws1.cell(row=5, column=col, value=header)
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = Alignment(horizontal='center', wrap_text=True)
    cell.border = thin_border

projects = [
    [1, "PRJ-01", "IPM", "Snehith", "Shahrukh", "Active", "", "", "Pending", "No leave pending", "On Track", "☐", ""],
    [2, "PRJ-02", "Procurement", "Snehith", "Sujit, Milan, Mehul, Sufyan, Yogesh, Vaishnavi", "Active", "", "", "Pending", "No leave pending", "On Track", "☐", ""],
    [3, "PRJ-03", "CIRR/SPOF", "Himanshu", "Sanket R, Dhiraj", "Active", "", "", "Pending", "No leave pending", "On Track", "☐", ""],
    [4, "PRJ-04", "Bryntum", "Bilal", "Shivam G", "Active", "", "", "Pending", "No leave pending", "On Track", "☐", ""],
    [5, "PRJ-05", "EOS", "Bilal", "Amol J, Pratik A", "Active", "", "", "Pending", "No leave pending", "On Track", "☐", ""],
    [6, "PRJ-06", "One Supply", "Manish", "Asmita, Rishabh, Akshay, Dipali, Kalash", "Active", "", "", "Pending", "No leave pending", "On Track", "☐", ""],
    [7, "PRJ-07", "SPS", "Jason", "Yatharth S, Pooja J, Puneet B, Adarsh Singh", "Active", "", "", "Pending", "No leave pending", "On Track", "☐", ""],
    [8, "PRJ-08", "Water", "Jai Kishan", "Sahil Kolpe", "Active", "", "", "Pending", "No leave pending", "On Track", "☐", ""],
    [9, "PRJ-09", "Metrofiber", "Dhira", "Yagendra D, Sanjay K, Deepa B, Satyam P, Aniket P, Yash Mittal", "Active", "", "", "Pending", "No leave pending", "On Track", "☐", ""],
    [10, "PRJ-10", "Power", "Jai Kishan", "Sahil Shah", "Active", "", "", "Pending", "No leave pending", "On Track", "☐", ""],
]

for row_idx, project in enumerate(projects, 6):
    for col_idx, value in enumerate(project, 1):
        cell = ws1.cell(row=row_idx, column=col_idx, value=value)
        cell.border = thin_border
        cell.alignment = Alignment(wrap_text=True, vertical='center')

col_widths = [4, 10, 14, 12, 45, 12, 25, 25, 14, 18, 12, 12, 20]
for i, width in enumerate(col_widths, 1):
    ws1.column_dimensions[get_column_letter(i)].width = width


# ============================================================
# SHEET 2: R&R Scorecard + Exceptions (EXECUTIVE VIEW)
# ============================================================
ws2 = wb.create_sheet("RnR Executive View")

# --- SECTION 1: SCORECARD ---
ws2['A1'] = "R&R Health Scorecard — Executive View"
ws2['A1'].font = title_font
ws2['A2'] = "RAG Status:  GREEN = All Good  |  AMBER = Needs Attention  |  RED = Action Required"
ws2['A2'].font = subtitle_font
ws2['A3'] = f"Last Updated: {datetime.now().strftime('%d-%b-%Y')}"
ws2['A3'].font = Font(italic=True, size=9, color="888888")

# Scorecard Headers
scorecard_headers = [
    "#", "Project", "Resource\nReadiness", "KT\nGovernance", 
    "Timesheet\nCompliance", "Leave &\nBackup", "Risk\nRadar", 
    "Client\nOps", "Health\nCheck-ins", "Overall\nScore"
]

for col, header in enumerate(scorecard_headers, 1):
    cell = ws2.cell(row=5, column=col, value=header)
    cell.font = header_font
    cell.fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
    cell.alignment = Alignment(horizontal='center', wrap_text=True, vertical='center')
    cell.border = thin_border

ws2.row_dimensions[5].height = 30

# Scorecard Data - all projects
project_names = ["IPM", "Procurement", "CIRR/SPOF", "Bryntum", "EOS",
                 "One Supply", "SPS", "Water", "Metrofiber", "Power"]

# Sample RAG data (G=Green, A=Amber, R=Red)
rag_data = [
    ["G", "G", "A", "G", "G", "G", "G"],   # IPM
    ["G", "G", "G", "A", "R", "G", "G"],   # Procurement
    ["G", "G", "A", "G", "G", "G", "G"],   # CIRR/SPOF
    ["G", "G", "A", "G", "G", "G", "G"],   # Bryntum
    ["G", "G", "A", "G", "G", "G", "G"],   # EOS
    ["G", "G", "G", "G", "G", "G", "G"],   # One Supply
    ["G", "G", "A", "G", "G", "G", "G"],   # SPS
    ["G", "G", "A", "G", "G", "G", "G"],   # Water
    ["G", "A", "A", "G", "G", "G", "G"],   # Metrofiber
    ["G", "G", "A", "G", "G", "G", "G"],   # Power
]

def get_rag_style(status):
    if status == "G":
        return green_fill, green_font, "GREEN"
    elif status == "A":
        return amber_fill, amber_font, "AMBER"
    else:
        return red_fill, red_font, "RED"

for row_idx, (proj, rag_row) in enumerate(zip(project_names, rag_data), 6):
    # Row number
    cell = ws2.cell(row=row_idx, column=1, value=row_idx - 5)
    cell.border = thin_border
    cell.alignment = Alignment(horizontal='center', vertical='center')
    
    # Project name
    cell = ws2.cell(row=row_idx, column=2, value=proj)
    cell.border = thin_border
    cell.font = Font(bold=True)
    cell.alignment = Alignment(vertical='center')
    
    # RAG statuses (Columns C to I = columns 3 to 9)
    for col_idx, status in enumerate(rag_row, 3):
        fill, font, label = get_rag_style(status)
        cell = ws2.cell(row=row_idx, column=col_idx, value=label)
        cell.fill = fill
        cell.font = font
        cell.border = thin_border
        cell.alignment = Alignment(horizontal='center', vertical='center')
    
    # Overall Score — FORMULA that auto-calculates based on RAG values
    # Logic: GREEN=100, AMBER=70, RED=40, then average across 7 categories
    # Formula uses COUNTIF to count each RAG status in the row (C to I)
    row = row_idx
    formula = (
        f'=ROUND('
        f'(COUNTIF(C{row}:I{row},"GREEN")*100'
        f'+COUNTIF(C{row}:I{row},"AMBER")*70'
        f'+COUNTIF(C{row}:I{row},"RED")*40)'
        f'/7,0)&"%"'
    )
    cell = ws2.cell(row=row_idx, column=10, value=formula)
    cell.border = thin_border
    cell.font = Font(bold=True, size=12)
    cell.alignment = Alignment(horizontal='center', vertical='center')

# Column widths for scorecard
sc_widths = [4, 14, 12, 12, 12, 12, 12, 12, 12, 12]
for i, width in enumerate(sc_widths, 1):
    ws2.column_dimensions[get_column_letter(i)].width = width


# --- SECTION 2: EXCEPTIONS TABLE ---
exception_start_row = 18

ws2.cell(row=exception_start_row, column=1, value="Exceptions & Items Needing Attention").font = section_font
ws2.cell(row=exception_start_row + 1, column=1, value="Only flagged items appear here. If empty = everything is on track.").font = subtitle_font

exc_headers = [
    "#", "Project", "Area of Concern", "What Happened", 
    "Action Taken", "Owner", "Status", "ETA to Resolve"
]

for col, header in enumerate(exc_headers, 1):
    cell = ws2.cell(row=exception_start_row + 3, column=col, value=header)
    cell.font = header_font
    cell.fill = PatternFill(start_color="C00000", end_color="C00000", fill_type="solid")
    cell.alignment = Alignment(horizontal='center', wrap_text=True)
    cell.border = thin_border

# Sample exceptions
exceptions = [
    [1, "Procurement", "Risk Radar", "Sujit unplanned leave - 3 days", "Milan assigned as backup, client informed", "Amol", "In Progress", "2 days"],
    [2, "Metrofiber", "KT Governance", "Sanjay K bandwidth stretched across 2 modules", "Discussed with Dhira, proposing split", "Amol", "Open", "1 week"],
    [3, "", "", "", "", "", "", ""],
    [4, "", "", "", "", "", "", ""],
    [5, "", "", "", "", "", "", ""],
]

for row_idx, exc in enumerate(exceptions, exception_start_row + 4):
    for col_idx, value in enumerate(exc, 1):
        cell = ws2.cell(row=row_idx, column=col_idx, value=value)
        cell.border = thin_border
        cell.alignment = Alignment(wrap_text=True, vertical='center')
    # Color the status cell
    status_val = exc[6] if len(exc) > 6 else ""
    if status_val == "In Progress":
        ws2.cell(row=row_idx, column=7).fill = amber_fill
        ws2.cell(row=row_idx, column=7).font = amber_font
    elif status_val == "Open":
        ws2.cell(row=row_idx, column=7).fill = red_fill
        ws2.cell(row=row_idx, column=7).font = red_font
    elif status_val == "Resolved":
        ws2.cell(row=row_idx, column=7).fill = green_fill
        ws2.cell(row=row_idx, column=7).font = green_font

# Adjust exception column widths
exc_widths = [4, 14, 16, 35, 35, 10, 12, 14]
for i, width in enumerate(exc_widths, 1):
    if ws2.column_dimensions[get_column_letter(i)].width < width:
        ws2.column_dimensions[get_column_letter(i)].width = width


# ============================================================
# SHEET 3: Onboarding Log
# ============================================================
ws3 = wb.create_sheet("Onboarding Log")

ws3['A1'] = "Onboarding Log — Detailed Tracking"
ws3['A1'].font = title_font
ws3['A2'] = "Track every new resource joining a project end-to-end."
ws3['A2'].font = subtitle_font

onb_headers = [
    "#", "Person Name", "Project", "Role", "Joining Date",
    "System Access\nGranted?", "KT Sessions\n(Count)", "KT Completed\nDate",
    "Client Intro\nDone?", "Buddy/Mentor\nAssigned", "30-Day\nCheck-in?",
    "Issues During\nOnboarding", "Status", "Remarks"
]

for col, header in enumerate(onb_headers, 1):
    cell = ws3.cell(row=4, column=col, value=header)
    cell.font = header_font
    cell.fill = PatternFill(start_color="548235", end_color="548235", fill_type="solid")
    cell.alignment = Alignment(horizontal='center', wrap_text=True, vertical='center')
    cell.border = thin_border

ws3.row_dimensions[4].height = 30

# Sample + empty rows
onb_sample = [
    [1, "Shahrukh", "IPM", "Developer", "15-Jan-2025", "Yes", "3", "20-Jan-2025", "Yes", "Snehith", "Yes", "None", "Completed", "Smooth onboarding"],
    [2, "", "", "", "", "", "", "", "", "", "", "", "", ""],
    [3, "", "", "", "", "", "", "", "", "", "", "", "", ""],
    [4, "", "", "", "", "", "", "", "", "", "", "", "", ""],
    [5, "", "", "", "", "", "", "", "", "", "", "", "", ""],
]
for row_idx, data in enumerate(onb_sample, 5):
    for col_idx, value in enumerate(data, 1):
        cell = ws3.cell(row=row_idx, column=col_idx, value=value)
        cell.border = thin_border
        cell.alignment = Alignment(wrap_text=True, vertical='center')

onb_widths = [4, 14, 14, 12, 13, 13, 12, 14, 12, 14, 12, 20, 12, 20]
for i, width in enumerate(onb_widths, 1):
    ws3.column_dimensions[get_column_letter(i)].width = width


# ============================================================
# SHEET 4: Leave Tracker
# ============================================================
ws4 = wb.create_sheet("Leave Tracker")

ws4['A1'] = "Leave & Backup Tracker"
ws4['A1'].font = title_font
ws4['A2'] = "Log all leave requests with backup & client communication status."
ws4['A2'].font = subtitle_font

leave_headers = [
    "#", "Person Name", "Project", "Leave Start", "Leave End",
    "Leave Type", "Total Days", "Backup Person", "Backup\nConfirmed?",
    "Client\nInformed?", "Handover\nDone?", "Impact on\nDelivery?", "Status", "Remarks"
]

for col, header in enumerate(leave_headers, 1):
    cell = ws4.cell(row=4, column=col, value=header)
    cell.font = header_font
    cell.fill = PatternFill(start_color="BF8F00", end_color="BF8F00", fill_type="solid")
    cell.alignment = Alignment(horizontal='center', wrap_text=True, vertical='center')
    cell.border = thin_border

ws4.row_dimensions[4].height = 30

for row_idx in range(5, 12):
    ws4.cell(row=row_idx, column=1, value=row_idx - 4).border = thin_border
    for col_idx in range(2, 15):
        cell = ws4.cell(row=row_idx, column=col_idx, value="")
        cell.border = thin_border

leave_widths = [4, 14, 14, 12, 12, 12, 10, 14, 12, 12, 12, 12, 10, 20]
for i, width in enumerate(leave_widths, 1):
    ws4.column_dimensions[get_column_letter(i)].width = width


# ============================================================
# SHEET 5: Risk Log
# ============================================================
ws5 = wb.create_sheet("Risk Log")

ws5['A1'] = "Risk & Issue Log"
ws5['A1'].font = title_font
ws5['A2'] = "Document all identified risks, actions taken, and resolution tracking."
ws5['A2'].font = subtitle_font

risk_headers = [
    "#", "Date\nIdentified", "Project", "Risk / Issue Description",
    "Severity\n(H/M/L)", "Category", "Reported By", "Assigned To",
    "Action Taken", "Resolution\nDate", "Status",
    "Escalated?", "Escalated To", "Remarks"
]

for col, header in enumerate(risk_headers, 1):
    cell = ws5.cell(row=4, column=col, value=header)
    cell.font = header_font
    cell.fill = PatternFill(start_color="C00000", end_color="C00000", fill_type="solid")
    cell.alignment = Alignment(horizontal='center', wrap_text=True, vertical='center')
    cell.border = thin_border

ws5.row_dimensions[4].height = 30

for row_idx in range(5, 12):
    ws5.cell(row=row_idx, column=1, value=row_idx - 4).border = thin_border
    for col_idx in range(2, 15):
        cell = ws5.cell(row=row_idx, column=col_idx, value="")
        cell.border = thin_border

risk_widths = [4, 12, 14, 35, 10, 14, 12, 12, 30, 12, 12, 10, 14, 20]
for i, width in enumerate(risk_widths, 1):
    ws5.column_dimensions[get_column_letter(i)].width = width


# ============================================================
# SHEET 6: Offboarding Log
# ============================================================
ws6 = wb.create_sheet("Offboarding Log")

ws6['A1'] = "Offboarding Log"
ws6['A1'].font = title_font
ws6['A2'] = "Track resource exits with KT, handover, and replacement status."
ws6['A2'].font = subtitle_font

off_headers = [
    "#", "Person Name", "Project", "Last Working\nDay",
    "Exit KT\nCompleted?", "KT Recipient", "Docs Handed\nOver?",
    "Access\nRevoked?", "Client\nInformed?", "Replacement\nIdentified?",
    "Replacement\nName", "Transition\nStatus", "Remarks"
]

for col, header in enumerate(off_headers, 1):
    cell = ws6.cell(row=4, column=col, value=header)
    cell.font = header_font
    cell.fill = PatternFill(start_color="7030A0", end_color="7030A0", fill_type="solid")
    cell.alignment = Alignment(horizontal='center', wrap_text=True, vertical='center')
    cell.border = thin_border

ws6.row_dimensions[4].height = 30

for row_idx in range(5, 10):
    ws6.cell(row=row_idx, column=1, value=row_idx - 4).border = thin_border
    for col_idx in range(2, 14):
        cell = ws6.cell(row=row_idx, column=col_idx, value="")
        cell.border = thin_border

off_widths = [4, 14, 14, 13, 12, 14, 13, 12, 12, 13, 14, 12, 20]
for i, width in enumerate(off_widths, 1):
    ws6.column_dimensions[get_column_letter(i)].width = width


# ============================================================
# SHEET 7: Reporting Tracker
# ============================================================
ws7 = wb.create_sheet("Reporting Tracker")

ws7['A1'] = "Reporting Tracker — Weekly / Biweekly / Monthly"
ws7['A1'].font = title_font
ws7['A2'] = "Track report submission status for Internal Stakeholders & External Client Leads."
ws7['A2'].font = subtitle_font

# Report Period Info
period_fill = PatternFill(start_color="D9E2F3", end_color="D9E2F3", fill_type="solid")
ws7['A4'] = "Current Reporting Period:"
ws7['A4'].font = Font(bold=True, size=11)
ws7['B4'] = "Week of 26-May-2026"
ws7['B4'].font = Font(bold=True, size=11, color="2F5496")
ws7['B4'].fill = period_fill
ws7['D4'] = "Biweekly:"
ws7['D4'].font = Font(bold=True, size=11)
ws7['E4'] = "12-May to 26-May-2026"
ws7['E4'].font = Font(bold=True, size=11, color="2F5496")
ws7['E4'].fill = period_fill
ws7['G4'] = "Monthly:"
ws7['G4'].font = Font(bold=True, size=11)
ws7['H4'] = "May 2026"
ws7['H4'].font = Font(bold=True, size=11, color="2F5496")
ws7['H4'].fill = period_fill

# Headers - grouped by frequency and audience
report_headers = [
    "#", "Project", 
    "Weekly\nInternal", "Weekly\nClient",
    "Biweekly\nInternal", "Biweekly\nClient",
    "Monthly\nInternal", "Monthly\nClient",
    "Last\nSubmitted", "Submitted By", "Remarks"
]

# Color coding for header groups
weekly_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
biweekly_fill = PatternFill(start_color="ED7D31", end_color="ED7D31", fill_type="solid")
monthly_fill = PatternFill(start_color="70AD47", end_color="70AD47", fill_type="solid")
info_fill = PatternFill(start_color="5B9BD5", end_color="5B9BD5", fill_type="solid")

header_fills = [
    header_fill, header_fill,  # #, Project
    weekly_fill, weekly_fill,  # Weekly Internal, Weekly Client
    biweekly_fill, biweekly_fill,  # Biweekly Internal, Biweekly Client
    monthly_fill, monthly_fill,  # Monthly Internal, Monthly Client
    info_fill, info_fill, info_fill  # Last Submitted, Submitted By, Remarks
]

for col, (header, fill) in enumerate(zip(report_headers, header_fills), 1):
    cell = ws7.cell(row=6, column=col, value=header)
    cell.font = header_font
    cell.fill = fill
    cell.alignment = Alignment(horizontal='center', wrap_text=True, vertical='center')
    cell.border = thin_border

ws7.row_dimensions[6].height = 32

# Data for all projects
report_data = [
    [1, "IPM", "Done", "Done", "N/A", "N/A", "Pending", "Pending", "", "", ""],
    [2, "Procurement", "Done", "Done", "N/A", "Done", "Pending", "Pending", "", "", ""],
    [3, "CIRR/SPOF", "Done", "Done", "N/A", "N/A", "Pending", "Pending", "", "", ""],
    [4, "Bryntum", "Done", "Done", "N/A", "N/A", "Pending", "Pending", "", "", ""],
    [5, "EOS", "Done", "Done", "N/A", "N/A", "Pending", "Pending", "", "", ""],
    [6, "One Supply", "Done", "Done", "Done", "Done", "Pending", "Pending", "", "", ""],
    [7, "SPS", "Done", "Done", "N/A", "N/A", "Pending", "Pending", "", "", ""],
    [8, "Water", "Done", "Done", "N/A", "N/A", "Pending", "Pending", "", "", ""],
    [9, "Metrofiber", "Done", "Done", "Done", "Done", "Pending", "Pending", "", "", ""],
    [10, "Power", "Done", "Done", "N/A", "N/A", "Pending", "Pending", "", "", ""],
]

# Status styling function
def style_report_status(cell, value):
    if value == "Done":
        cell.fill = green_fill
        cell.font = green_font
    elif value == "Pending":
        cell.fill = amber_fill
        cell.font = amber_font
    elif value == "Late":
        cell.fill = red_fill
        cell.font = red_font
    elif value == "N/A":
        cell.fill = PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid")
        cell.font = Font(italic=True, color="999999")

for row_idx, row_data in enumerate(report_data, 7):
    for col_idx, value in enumerate(row_data, 1):
        cell = ws7.cell(row=row_idx, column=col_idx, value=value)
        cell.border = thin_border
        cell.alignment = Alignment(horizontal='center', wrap_text=True, vertical='center')
        # Apply status styling to report columns (3 to 8)
        if 3 <= col_idx <= 8 and value:
            style_report_status(cell, value)

# Legend at bottom
legend_row = 19
ws7.cell(row=legend_row, column=1, value="Legend:").font = Font(bold=True, size=10)

ws7.cell(row=legend_row, column=2, value="Done").fill = green_fill
ws7.cell(row=legend_row, column=2).font = green_font
ws7.cell(row=legend_row, column=3, value="Pending").fill = amber_fill
ws7.cell(row=legend_row, column=3).font = amber_font
ws7.cell(row=legend_row, column=4, value="Late").fill = red_fill
ws7.cell(row=legend_row, column=4).font = red_font
ws7.cell(row=legend_row, column=5, value="N/A").fill = PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid")
ws7.cell(row=legend_row, column=5).font = Font(italic=True, color="999999")

ws7.cell(row=legend_row + 1, column=1, value="Instructions:").font = Font(bold=True, size=10)
ws7.cell(row=legend_row + 1, column=2, value="Update status to Done/Pending/Late after each reporting cycle. Change 'Current Reporting Period' dates at the top each cycle.").font = subtitle_font

# Column widths
rpt_widths = [4, 14, 12, 12, 12, 12, 12, 12, 13, 12, 25]
for i, width in enumerate(rpt_widths, 1):
    ws7.column_dimensions[get_column_letter(i)].width = width


# ============================================================
# Save
# ============================================================
wb.save("/projects/sandbox/TP/mindZvue_Project_Tracker_V2.xlsx")
print("✅ Enhanced Excel V2 created successfully!")
print("Sheets: Project Tracker | RnR Executive View | Onboarding Log | Leave Tracker | Risk Log | Offboarding Log | Reporting Tracker")
