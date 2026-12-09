from api.db.managers.petition_manager import PetitionManager


def test_update_petition_replaces_loaded_budget_positions(
    db_session, petition_student_action
):
    petition = petition_student_action
    old_ids = {bp.id for bp in petition.budget_positions}  # loads the collection

    updated = PetitionManager(db_session).update_petition(
        petition,
        {
            "budget_positions": [
                {
                    "budget_position": "WHK",
                    "budget_approver": "approver@uni-frankfurt.de",
                    "percentage": 100.0,
                }
            ]
        },
    )

    assert [bp.budget_position for bp in updated.budget_positions] == ["WHK"]
    assert not old_ids & {bp.id for bp in updated.budget_positions}
