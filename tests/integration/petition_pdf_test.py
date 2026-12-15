import uuid
from datetime import date
from io import BytesIO

import pikepdf
import pytest
from fpdf.table import Table

from api.db.schema.budget_position import BudgetPosition


@pytest.fixture
def petition(petition_student_action):
    petition_student_action.supervisor_mail = "supervisor@uni-frankfurt.de"
    return petition_student_action


@pytest.fixture
def printed_rows(monkeypatch):
    """Record all table rows written into the PDF."""
    printed = []
    original_row = Table.row

    def recording_row(self, cells=(), *args, **kwargs):
        printed.append(tuple(cells))
        return original_row(self, cells, *args, **kwargs)

    monkeypatch.setattr(Table, "row", recording_row)
    return printed


@pytest.fixture
def download(client, as_clerk_payload):
    as_clerk_payload({"sub": str(uuid.uuid4())})
    return lambda petition: client.get(f"/clerk/petitions/{petition.id}/petition-pdf")


def _page_count(response):
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    with pikepdf.open(BytesIO(response.content)) as pdf:
        return len(pdf.pages)


def test_petition_pdf_without_exceptions(download, petition, printed_rows):
    assert _page_count(download(petition)) == 1

    assert ("Vertragsbeginn", "01.03.2025") in printed_rows
    assert ("Vertragsende", "30.06.2025") in printed_rows
    assert ("Vertragsumfang (h/Monat)", "8:00") in printed_rows
    assert ("SHK", "100 %", "approver@uni-frankfurt.de", "Nein") in printed_rows
    assert "Grund" not in [row[0] for row in printed_rows]


def test_petition_pdf_with_exceptions(download, petition, printed_rows, db_session):
    petition.minutes = 2130
    petition.time_exce_course = True
    petition.time_exce_name = "„Übung“ – Prof. Łukasz"
    petition.time_exce_time = 35
    petition.duration_exce_student = True
    petition.duration_exce_name = "Auslandssemester"
    petition.duration_exce_start = date(2025, 3, 1)
    petition.duration_exce_end = date(2025, 6, 30)
    db_session.flush()

    assert _page_count(download(petition)) == 1

    assert ("Vertragsumfang (h/Monat)", "35:30") in printed_rows
    assert ("Grund", "Rahmen der Veranstaltung") in printed_rows
    assert ("Beschreibung", "„Übung“ – Prof. ?ukasz") in printed_rows
    assert ("Zeitlicher Umfang der Veranstaltung (h/Monat)", "35") in printed_rows
    assert ("Grund", "Wunsch des*der Studierenden") in printed_rows
    assert ("Beschreibung", "Auslandssemester") in printed_rows
    assert ("Startdatum der Abweichung", "01.03.2025") in printed_rows
    assert ("Enddatum der Abweichung", "30.06.2025") in printed_rows


def test_petition_pdf_lists_all_budget_positions_across_pages(
    download, petition, printed_rows, db_session
):
    for i in range(60):
        db_session.add(
            BudgetPosition(
                petition_id=petition.id,
                budget_position=f"KST-{i}",
                budget_approver="approver@uni-frankfurt.de",
                percentage=12.5,
                budget_position_approved=True,
            )
        )
    db_session.flush()
    db_session.expire(petition)

    assert _page_count(download(petition)) > 1

    for i in range(60):
        row = (f"KST-{i}", "12,5 %", "approver@uni-frankfurt.de", "Ja")
        assert row in printed_rows
