from pathlib import Path

from app.persistence.metadata_store import IngestionJobStatus, MetadataStore, StoredObject


def test_metadata_store_creates_and_claims_job(tmp_path: Path) -> None:
    store = MetadataStore(tmp_path / 'metadata.db')
    job = store.create_ingestion_job(
        stored_object=StoredObject(
            object_id='obj-1',
            original_filename='report.md',
            stored_path=str(tmp_path / 'report.md'),
            content_type='text/markdown',
            size_bytes=12,
            checksum='abc',
        ),
        source_path='report.md',
        title='report',
        file_type='md',
    )

    claimed = store.claim_next_job()

    assert job['job_id'] == claimed['job_id']
    assert claimed['status'] == IngestionJobStatus.PROCESSING


def test_metadata_store_marks_completed(tmp_path: Path) -> None:
    store = MetadataStore(tmp_path / 'metadata.db')
    job = store.create_ingestion_job(
        stored_object=StoredObject(
            object_id='obj-2',
            original_filename='report.md',
            stored_path=str(tmp_path / 'report.md'),
            content_type='text/markdown',
            size_bytes=12,
            checksum='abc',
        ),
        source_path='report.md',
        title='report',
        file_type='md',
    )
    store.claim_next_job()
    store.complete_job(
        job_id=job['job_id'],
        title='report',
        source_path='report.md',
        file_type='md',
        chunk_count=3,
    )

    updated_job = store.get_job(job['job_id'])
    documents = store.list_documents()

    assert updated_job is not None
    assert updated_job['status'] == IngestionJobStatus.COMPLETED
    assert documents[0]['chunk_count'] == 3
