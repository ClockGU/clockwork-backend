import uuid
from datetime import date
from io import BytesIO

import pikepdf
import pytest

from api.db.schema.employee import Gender
from api.db.schema.prev_employment import PrevEmployment


@pytest.fixture
def download(client, as_clerk_payload, petition_student_action, student_employee):
    as_clerk_payload({"sub": str(uuid.uuid4())})
    return lambda: client.get(
        f"/clerk/petitions/{petition_student_action.id}/student-data-pdf"
    )


def _page_count(response):
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    with pikepdf.open(BytesIO(response.content)) as pdf:
        return len(pdf.pages)


def test_student_data_pdf(download, student_employee, printed_rows, db_session):
    student_employee.city = "Frankfurt am Main"
    student_employee.gender = Gender.FEMALE
    db_session.flush()

    assert _page_count(download()) == 1

    assert ("Nachname", "Student") in printed_rows
    assert ("Vorname", "Test") in printed_rows
    assert ("Geschlecht", "weiblich") in printed_rows
    assert ("Geburtsdatum", "01.01.2000") in printed_rows
    assert ("Familienstand", "ledig") in printed_rows
    assert ("PLZ, Wohnort", "60323 Frankfurt am Main") in printed_rows
    assert ("IBAN", "DE89 3704 0044 0532 0130 00") in printed_rows
    assert "Von" not in [row[0] for row in printed_rows]


def test_student_data_pdf_with_missing_optional_data(download, printed_rows):
    assert _page_count(download()) == 1

    assert ("Geschlecht", "keine Angabe") in printed_rows
    assert ("PLZ, Wohnort", "60323") in printed_rows
    assert ("Bereits beschäftigt gewesen", "Nein") in printed_rows


def test_student_data_pdf_prev_employment_without_employer_defaults_to_gu(
    download, student_employee, printed_rows, db_session
):
    db_session.add(
        PrevEmployment(
            user_account=student_employee.user_account,
            start=date(2024, 1, 1),
            end=date(2024, 6, 30),
        )
    )
    db_session.flush()

    assert _page_count(download()) == 1

    assert ("Bereits beschäftigt gewesen", "Ja") in printed_rows
    assert ("01.01.2024", "30.06.2024", "GU") in printed_rows


def test_student_data_pdf_lists_all_prev_employments_across_pages(
    download, student_employee, printed_rows, db_session
):
    for i in range(80):
        db_session.add(
            PrevEmployment(
                user_account=student_employee.user_account,
                start=date(2020, 1, 1),
                end=date(2020, 6, 30),
                employer_name=f"Arbeitgeber {i}",
            )
        )
    db_session.flush()

    assert _page_count(download()) > 1

    for i in range(80):
        assert ("01.01.2020", "30.06.2020", f"Arbeitgeber {i}") in printed_rows
