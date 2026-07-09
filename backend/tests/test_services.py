from datetime import date, time

from app.schemas.interaction import SampleOut
from app.services.hcp_service import search_hcps
from app.services.interaction_service import add_material_sample, create_follow_up, create_interaction, edit_interaction


def test_hcp_search_partial_case_insensitive(db):
    matches = search_hcps(db, name="anjali", specialty="cardio", city="pune")
    assert len(matches) == 1
    assert matches[0].name == "Dr. Anjali Sharma"


def test_create_interaction(db):
    result = create_interaction(
        db,
        hcp_name="Dr. Anjali Sharma",
        interaction_type="Meeting",
        interaction_date=date(2026, 7, 8),
        interaction_time=time(14, 30),
        topics_discussed=["CardioX efficacy", "CardioX dosage"],
        sentiment="Positive",
        materials_shared=["CardioX Efficacy Brochure"],
    )
    assert result.hcp.name == "Dr. Anjali Sharma"
    assert result.materials_shared == ["CardioX Efficacy Brochure"]


def test_edit_interaction_patch_preserves_unspecified_fields(db):
    original = create_interaction(
        db,
        hcp_name="Dr. Anjali Sharma",
        interaction_type="Meeting",
        interaction_date=date(2026, 7, 8),
        interaction_time=time(14, 30),
        topics_discussed=["CardioX efficacy", "CardioX dosage"],
        sentiment="Positive",
        materials_shared=["CardioX Efficacy Brochure"],
    )
    updated = edit_interaction(db, original.id, {"sentiment": "Neutral"})
    assert updated.sentiment == "Neutral"
    assert updated.hcp.name == "Dr. Anjali Sharma"
    assert updated.interaction_type == "Meeting"
    assert updated.interaction_date == date(2026, 7, 8)
    assert updated.interaction_time == time(14, 30)
    assert updated.topics_discussed == ["CardioX efficacy", "CardioX dosage"]
    assert updated.materials_shared == ["CardioX Efficacy Brochure"]


def test_material_and_sample_append(db):
    original = create_interaction(db, hcp_name="Dr. Anjali Sharma", materials_shared=["CardioX Efficacy Brochure"])
    updated = add_material_sample(
        db,
        original.id,
        materials=["CardioX Safety Brochure", "CardioX Efficacy Brochure"],
        samples=[SampleOut(product_name="CardioX starter samples", quantity=3)],
    )
    assert updated.materials_shared == ["CardioX Efficacy Brochure", "CardioX Safety Brochure"]
    assert updated.samples_distributed[0].product_name == "CardioX starter samples"
    assert updated.samples_distributed[0].quantity == 3


def test_create_follow_up(db):
    original = create_interaction(db, hcp_name="Dr. Anjali Sharma")
    updated = create_follow_up(db, original.id, date(2026, 7, 17), "Discuss CardioX safety data")
    assert updated.follow_up is not None
    assert updated.follow_up.due_date == date(2026, 7, 17)
    assert updated.follow_up.purpose == "Discuss CardioX safety data"

