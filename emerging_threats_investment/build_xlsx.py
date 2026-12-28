"""Builds the Excel model with live formulas (needs openpyxl). Amounts in million UAH."""
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from invest import V7
wb = Workbook(); bold = Font(bold=True); inp = PatternFill("solid", fgColor="FFF2CC")
def sheet(ws, formula7):
    ws["A1"] = "Independent Work No. 4, variant 7, million UAH. " + ("Check: formula (7), AS = ALE*E - AC, with AC = C_in" if formula7 else "Method of Table 1: AS = ALE*E - TCO_F")
    ws["A1"].font = bold
    for r, (n, v) in enumerate([("Discount rate r", V7["r"]), ("Efficiency E", V7["e"]), ("Baseline TCO_T", V7["tco_t"]), ("ALE", V7["ale"])], 3):
        ws.cell(r, 1, n); ws.cell(r, 2, v).fill = inp
    ws.append([]); heads = ["Parameter", "Initial"] + [f"Year {k}" for k in range(1, 6)] + ["Total"]
    for c, h in enumerate(heads, 1): ws.cell(8, c, h).font = bold
    names = ["k", "Implementation costs C_in", "Cumulative project costs", "Actual TCO_F", "TCO savings B = TCO_T - TCO_F", "Annual savings AS",
             "Total annual benefit AS + B", "Net cash flow", "Discount factor", "Discounted cash flow", "Cumulative cash flow", "Cumulative discounted cash flow"]
    for i, n in enumerate(names): ws.cell(9 + i, 1, n)
    for k, col in enumerate("BCDEFG"):
        p = chr(ord(col) - 1)
        ws[f"{col}9"] = k; ws[f"{col}10"] = V7["C"][k]; ws[f"{col}10"].fill = inp
        ws[f"{col}11"] = f"=SUM($B10:{col}10)"
        if k:
            ws[f"{col}12"] = V7["tco_f"][k - 1]; ws[f"{col}12"].fill = inp
            ws[f"{col}13"] = f"=$B$5-{col}12"
            ws[f"{col}14"] = f"=$B$6*$B$4-{col}10" if formula7 else f"=$B$6*$B$4-{col}12"
            ws[f"{col}15"] = f"={col}13+{col}14"
            ws[f"{col}16"] = f"={col}15" if formula7 else f"={col}15-{col}10"
        else:
            ws["B16"] = "=-B10"
        ws[f"{col}17"] = f"=1/(1+$B$3)^{col}9"; ws[f"{col}18"] = f"={col}16*{col}17"
        ws[f"{col}19"] = f"={col}16" if not k else f"={p}19+{col}16"
        ws[f"{col}20"] = f"={col}18" if not k else f"={p}20+{col}18"
    for r in (10, 12, 13, 14, 15, 16, 18): ws[f"H{r}"] = f"=SUM(B{r}:G{r})"
    for r, (n, f) in enumerate([("NPV", "=SUM(B18:G18)"), ("PI = discounted flows of years 1-5 / initial cost", "=SUM(C18:G18)/B10"),
                                ("IRR", f"=IRR(B16:G16,{1 if formula7 else -0.3})"), ("NPV of costs", "=SUMPRODUCT(B10:G10,B17:G17)"),
                                ("Payback period, years", '=IFERROR(INDEX(C9:G9,MATCH(TRUE,INDEX(C19:G19>=0,0),0)),"not reached")'),
                                ("Discounted payback period, years", '=IFERROR(INDEX(C9:G9,MATCH(TRUE,INDEX(C20:G20>=0,0),0)),"not reached")')], 22):
        ws.cell(r, 1, n).font = bold; ws.cell(r, 2, f)
    for row in ws["B9:H20"]:
        for c in row: c.number_format = "0.000"
    for col in "BCDEFG": ws[f"{col}9"].number_format = "0"
    ws["B22"].number_format = ws["B23"].number_format = ws["B25"].number_format = "0.000"; ws["B24"].number_format = "0.0%"
    ws.column_dimensions["A"].width = 50
ws = wb.active; ws.title = "Table 1 method"; sheet(ws, False); sheet(wb.create_sheet("Formula 7 check"), True)
wb.save("Independent_Work_04_Variant_7.xlsx")
