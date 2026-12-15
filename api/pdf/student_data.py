from io import BytesIO

from fpdf.fonts import FontFace

from api.db.schema.employee import Gender
from api.pdf._layout import (
    add_heading,
    add_key_value_table,
    format_date,
    new_pdf,
    printable,
)
from api.pydantic_models import EmployeeRead

GENDER_LABELS = {
    Gender.FEMALE: "weiblich",
    Gender.MALE: "männlich",
    Gender.OTHER: "divers",
}


def _format_iban(iban: str) -> str:
    iban = iban.replace(" ", "")
    return " ".join(iban[i : i + 4] for i in range(0, len(iban), 4))


def create_student_data_pdf(employee: EmployeeRead, prev_employments: list) -> BytesIO:
    pdf = new_pdf("Personalstammdaten")

    add_heading(pdf, "Persönliche Angaben")
    add_key_value_table(
        pdf,
        [
            ("Nachname", employee.last_name or "-"),
            ("Vorname", employee.first_name or "-"),
            ("Geschlecht", GENDER_LABELS.get(employee.gender, "keine Angabe")),
            (
                "Geburtsdatum",
                format_date(employee.date_of_birth) if employee.date_of_birth else "-",
            ),
            ("Geburtsort", employee.city_of_birth or "-"),
            ("Staatsangehörigkeit", employee.nationality or "-"),
            (
                "Familienstand",
                "-"
                if employee.single is None
                else "ledig" if employee.single else "verheiratet",
            ),
            ("Adresse", employee.address or "-"),
            (
                "PLZ, Wohnort",
                " ".join(filter(None, [employee.postal_code, employee.city])) or "-",
            ),
            ("Telefon", employee.telephone_number or "-"),
            ("E-Mail", employee.user_email or "-"),
            ("Krankenkasse", employee.health_insurance or "-"),
        ],
    )

    add_heading(pdf, "Bankverbindung")
    add_key_value_table(
        pdf,
        [
            ("IBAN", _format_iban(employee.iban) if employee.iban else "-"),
        ],
    )

    add_heading(pdf, "Vorbeschäftigungen")
    add_key_value_table(
        pdf,
        [
            (
                "Bereits beschäftigt gewesen",
                "Ja" if prev_employments else "Nein",
            ),
        ],
    )
    if prev_employments:
        pdf.ln(3)
        with pdf.table(
            col_widths=(2, 2, 6),
            text_align="LEFT",
            headings_style=FontFace(emphasis="BOLD"),
        ) as table:
            table.row(("Von", "Bis", "Arbeitgeber / Hochschule"))
            for prev_emp in prev_employments:
                table.row(
                    (
                        format_date(prev_emp.start),
                        format_date(prev_emp.end),
                        printable(prev_emp.employer_name or "GU"),
                    )
                )

    return BytesIO(pdf.output())
