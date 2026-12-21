from pathlib import Path
from fpdf import FPDF


def create_complex_sample_pdf(output_path: str = "q3_fintech_report.pdf") -> Path:
    """Text + Financial Table + Visual Bar Chart wala 1-page complex PDF banata hai."""
    pdf = FPDF()
    pdf.add_page()

    # 1. Header & Text Section
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, "BharatPay FinTech - Q3 FY26 Performance Report", ln=True)
    pdf.set_font("Helvetica", "", 11)
    pdf.multi_cell(
        0,
        7,
        "Executive Summary: In Q3 FY26, BharatPay expanded to 180 Tier-2 cities across India. "
        "UPI merchant adoption drove record growth while cloud infra costs dropped by 14%.",
    )
    pdf.ln(5)

    # 2. Structured Financial Table
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 8, "1. Quarterly Revenue & Profit Breakdown (INR Crores)", ln=True)
    headers = ["Quarter", "UPI Revenue", "Loan Book", "Net Profit"]
    rows = [
        ["Q1 FY26", "120 Cr", "45 Cr", "18 Cr"],
        ["Q2 FY26", "155 Cr", "60 Cr", "24 Cr"],
        ["Q3 FY26", "210 Cr", "85 Cr", "39 Cr"],
    ]

    pdf.set_font("Helvetica", "B", 10)
    for col in headers:
        pdf.cell(45, 8, col, border=1, align="C")
    pdf.ln()

    pdf.set_font("Helvetica", "", 10)
    for row in rows:
        for val in row:
            pdf.cell(45, 8, val, border=1, align="C")
        pdf.ln()
    pdf.ln(8)

    # 3. Visual Bar Chart (Drawn as graphic rectangles — normal text parsers ise miss kar dete hain!)
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 8, "2. Visual Chart: Monthly Active Merchants (in Lakhs)", ln=True)
    pdf.ln(4)

    chart_data = [("Oct", 42), ("Nov", 58), ("Dec", 79)]
    base_y = pdf.get_y() + 45
    start_x = 30

    for idx, (month, value) in enumerate(chart_data):
        bar_height = value * 0.5
        x = start_x + idx * 45
        y = base_y - bar_height
        pdf.set_fill_color(41, 128, 185)
        pdf.rect(x, y, 25, bar_height, style="F")
        pdf.set_xy(x, y - 7)
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(25, 6, f"{value}L", align="C")
        pdf.set_xy(x, base_y + 2)
        pdf.cell(25, 6, month, align="C")

    path = Path(output_path)
    pdf.output(str(path))
    return path



