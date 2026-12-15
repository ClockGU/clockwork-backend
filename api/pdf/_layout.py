from datetime import date

from fpdf import FPDF

FONT = "Helvetica"
FONT_ENCODING = "windows-1252"  # what the built-in PDF fonts can display


def format_date(value: date) -> str:
    return value.strftime("%d.%m.%Y")


def printable(text: str) -> str:
    """Replace characters missing in the built-in fonts (e.g. "ł") by "?"."""
    return text.encode(FONT_ENCODING, errors="replace").decode(FONT_ENCODING)


def new_pdf(title: str) -> FPDF:
    pdf = FPDF()
    pdf.core_fonts_encoding = FONT_ENCODING
    pdf.add_page()
    pdf.set_font(FONT, style="B", size=15)
    pdf.cell(text=title, new_x="LMARGIN", new_y="NEXT")
    return pdf


def add_heading(pdf: FPDF, text: str) -> None:
    pdf.ln(5)
    pdf.set_font(FONT, style="B", size=11)
    pdf.cell(text=text, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(1)
    pdf.set_font(FONT, size=9)


def add_key_value_table(pdf: FPDF, rows: list[tuple[str, str]]) -> None:
    with pdf.table(
        col_widths=(2, 3), text_align="LEFT", first_row_as_headings=False
    ) as table:
        for row in rows:
            table.row([printable(cell) for cell in row])
