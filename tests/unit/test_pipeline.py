from datetime import date

import pytest
import requests

from src.ingestion import open_meteo as om


class Resp:
    def __init__(self, code):
        self.status_code = code

    def raise_for_status(self):
        pass

    def json(self):
        return {"ok": True}


class Session:
    def __init__(self, codes):
        self.codes = iter(codes)

    def get(self, *a, **k):
        return Resp(next(self.codes))


def test_retry_after_rate_limit():
    waits = []
    assert om.fetch({}, session=Session([429, 503, 200]), sleep=waits.append) == {"ok": True}
    assert waits == [1, 2]


def test_retry_exhausted():
    with pytest.raises(requests.ConnectionError):
        om.fetch({}, retries=2, session=Session([500, 500]), sleep=lambda s: None)


def test_chunks_cover_range_without_overlap():
    chunks = list(om.date_chunks(date(2025, 1, 1), date(2025, 7, 1)))
    assert sum((b - a).days + 1 for a, b in chunks) == 182


def test_watermark_lookback():
    assert om.start_from("2026-01-10", "2025-01-01") == date(2026, 1, 8)
    assert om.start_from(None, "2025-01-01") == date(2025, 1, 1)
