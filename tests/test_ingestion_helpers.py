from app.services.ingestion import build_qdrant_point_id
from app.services.storage import build_storage_key


def test_build_qdrant_point_id_is_stable_for_same_chunk():
    point_id_one = build_qdrant_point_id("study-materials/ncert.pdf", 3)
    point_id_two = build_qdrant_point_id("study-materials/ncert.pdf", 3)

    assert point_id_one == point_id_two


def test_build_qdrant_point_id_changes_for_different_chunks():
    point_id_one = build_qdrant_point_id("study-materials/ncert.pdf", 3)
    point_id_two = build_qdrant_point_id("study-materials/ncert.pdf", 4)

    assert point_id_one != point_id_two


def test_build_storage_key_keeps_folder_and_pdf_name():
    object_key = build_storage_key("NCERT Geography.pdf", folder="study-materials")

    assert object_key.startswith("study-materials/")
    assert object_key.endswith("_NCERT_Geography.pdf")
