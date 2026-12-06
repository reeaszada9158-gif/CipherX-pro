import pytest
from encryption.qr_crypto import _make_part_records, _records_to_encrypted_data


def test_qr_payload_is_split_and_reassembled_in_order():
    raw = bytes(range(256)) * 5
    records = _make_part_records(raw, chunk_size=300)
    assert len(records) > 1
    assert _records_to_encrypted_data(list(reversed(records))) == raw


def test_missing_part_is_reported():
    records = _make_part_records(b"x" * 2000, chunk_size=500)
    with pytest.raises(ValueError, match="Missing QR parts"):
        _records_to_encrypted_data(records[:-1])


def test_duplicate_part_is_rejected():
    records = _make_part_records(b"x" * 2000, chunk_size=500)
    with pytest.raises(ValueError, match="more than once"):
        _records_to_encrypted_data(records + [records[0]])


def test_mixed_sessions_are_rejected():
    first = _make_part_records(b"one")[0]
    second = _make_part_records(b"two")[0]
    with pytest.raises(ValueError, match="different sessions"):
        _records_to_encrypted_data([first, second])


def test_invalid_chunk_size_is_rejected():
    with pytest.raises(ValueError):
        _make_part_records(b"data", chunk_size=5000)
