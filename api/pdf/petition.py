from io import BytesIO

from fpdf.fonts import FontFace

from api.pdf._layout import (
    add_heading,
    add_key_value_table,
    format_date,
    new_pdf,
    printable,
)
from api.pydantic_models import PetitionRead


def _format_minutes(minutes: int) -> str:
    return f"{minutes // 60}:{minutes % 60:02d}"


def _exception_reason(course: bool | None, student: bool | None) -> str:
    if course:
        return "Rahmen der Veranstaltung"
    if student:
        return "Wunsch des*der Studierenden"
    return "-"


def create_petition_pdf(petition: PetitionRead) -> BytesIO:
    pdf = new_pdf("Antragsdaten")

    add_heading(pdf, "Allgemeine Angaben")
    add_key_value_table(
        pdf,
        [
            ("Antrags-ID", str(petition.id)),
            ("Vertragsbeginn", format_date(petition.start_date)),
            ("Vertragsende", format_date(petition.end_date)),
            ("Vertragsumfang (h/Monat)", _format_minutes(petition.minutes)),
            ("Organisationseinheit", petition.org_unit),
            ("EOS-Nummer", petition.eos_number),
            ("Bachelorabschluss vorhanden", "Ja" if petition.ba_degree else "Nein"),
            ("E-Mail Student*in", petition.student_mail),
            ("E-Mail Supervisor", petition.supervisor_mail),
        ],
    )

    add_heading(pdf, "Kostenstellen")
    with pdf.table(
        col_widths=(4, 2, 5, 2),
        text_align="LEFT",
        headings_style=FontFace(emphasis="BOLD"),
    ) as table:
        table.row(("Kostenstelle", "Prozentsatz", "Verantwortliche*r", "Genehmigt"))
        for position in petition.budget_positions:
            table.row(
                (
                    printable(position.budget_position),
                    f"{position.percentage:g} %".replace(".", ","),
                    position.budget_approver,
                    "Ja" if position.budget_position_approved else "Nein",
                )
            )

    if petition.time_exce_name:
        add_heading(pdf, "Ausnahme Mindestumfang")
        add_key_value_table(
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
        add_heading(pdf, "Ausnahme Mindestvertragslaufzeit")
        add_key_value_table(
            pdf,
            [
                (
                    "Grund",
                    _exception_reason(
                        petition.duration_exce_course, petition.duration_exce_student
                    ),
                ),
                ("Beschreibung", petition.duration_exce_name),
                ("Startdatum der Abweichung", format_date(start) if start else "-"),
                ("Enddatum der Abweichung", format_date(end) if end else "-"),
            ],
        )

    return BytesIO(pdf.output())
