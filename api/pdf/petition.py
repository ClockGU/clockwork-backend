from datetime import date
from io import BytesIO

from fpdf import FPDF
from fpdf.fonts import FontFace

from api.pydantic_models import PetitionRead

FONT = "Helvetica"
FONT_ENCODING = "windows-1252"  # what the built-in PDF fonts can display


def _format_date(value: date) -> str:
    return value.strftime("%d.%m.%Y")


def _format_minutes(minutes: int) -> str:
    return f"{minutes // 60}:{minutes % 60:02d}"


def _printable(text: str) -> str:
    """Replace characters missing in the built-in fonts (e.g. "ł") by "?"."""
    return text.encode(FONT_ENCODING, errors="replace").decode(FONT_ENCODING)


def _exception_reason(course: bool | None, student: bool | None) -> str:
    if course:
        return "Rahmen der Veranstaltung"
    if student:
        return "Wunsch des*der Studierenden"
    return "-"


def _add_heading(pdf: FPDF, text: str) -> None:
    pdf.ln(5)
    pdf.set_font(FONT, style="B", size=11)
    pdf.cell(text=text, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(1)
    pdf.set_font(FONT, size=9)


def _add_key_value_table(pdf: FPDF, rows: list[tuple[str, str]]) -> None:
    with pdf.table(
        col_widths=(2, 3), text_align="LEFT", first_row_as_headings=False
    ) as table:
        for row in rows:
            table.row([_printable(cell) for cell in row])


def create_petition_pdf(petition: PetitionRead) -> BytesIO:
    pdf = FPDF()
    pdf.core_fonts_encoding = FONT_ENCODING
    pdf.add_page()

    pdf.set_font(FONT, style="B", size=15)
    pdf.cell(text="Antragsdaten", new_x="LMARGIN", new_y="NEXT")

    _add_heading(pdf, "Allgemeine Angaben")
    _add_key_value_table(
        pdf,
        [
            ("Antrags-ID", str(petition.id)),
            ("Vertragsbeginn", _format_date(petition.start_date)),
            ("Vertragsende", _format_date(petition.end_date)),
            ("Vertragsumfang (h/Monat)", _format_minutes(petition.minutes)),
            ("Organisationseinheit", petition.org_unit),
            ("EOS-Nummer", petition.eos_number),
            ("Bachelorabschluss vorhanden", "Ja" if petition.ba_degree else "Nein"),
            ("E-Mail Student*in", petition.student_mail),
            ("E-Mail Supervisor", petition.supervisor_mail),
        ],
    )

    _add_heading(pdf, "Kostenstellen")
    with pdf.table(
        col_widths=(4, 2, 5, 2),
        text_align="LEFT",
        headings_style=FontFace(emphasis="BOLD"),
    ) as table:
        table.row(("Kostenstelle", "Prozentsatz", "Verantwortliche*r", "Genehmigt"))
        for position in petition.budget_positions:
            table.row(
                (
                    _printable(position.budget_position),
                    f"{position.percentage:g} %".replace(".", ","),
                    position.budget_approver,
                    "Ja" if position.budget_position_approved else "Nein",
                )
            )

    if petition.time_exce_name:
        _add_heading(pdf, "Ausnahme Mindestumfang")
        _add_key_value_table(
            pdf,
            [
                (
                    "Grund",
                    _exception_reason(
                        petition.time_exce_course, petition.time_exce_student
                    ),
                ),
                ("Beschreibung", petition.time_exce_name),
                (
                    "Zeitlicher Umfang der Veranstaltung (h/Monat)",
                    str(petition.time_exce_time or "-"),
                ),
            ],
        )

    if petition.duration_exce_name:
        start, end = petition.duration_exce_start, petition.duration_exce_end
        _add_heading(pdf, "Ausnahme Mindestvertragslaufzeit")
        _add_key_value_table(
            pdf,
            [
                (
                    "Grund",
                    _exception_reason(
                        petition.duration_exce_course, petition.duration_exce_student
                    ),
                ),
                ("Beschreibung", petition.duration_exce_name),
                ("Startdatum der Abweichung", _format_date(start) if start else "-"),
                ("Enddatum der Abweichung", _format_date(end) if end else "-"),
            ],
        )

    return BytesIO(pdf.output())
