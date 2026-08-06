from typing import Any
from typing import cast

import pytest

from librenms_mcp.librenms_client import LibreNMSClient
from librenms_mcp.tools.alerts import _fetch_alert_template
from librenms_mcp.tools.alerts import _fetch_alert_templates
from librenms_mcp.tools.alerts import _normalize_alert_template_payload
from librenms_mcp.tools.alerts import _save_alert_template


class _FakeClient:
    def __init__(self) -> None:
        self.calls: list[tuple[str, str, dict[str, Any] | None]] = []

    async def get(self, path: str, params: dict | None = None) -> dict:
        self.calls.append(("GET", path, params))
        return {"status": "ok"}

    async def post(self, path: str, data: dict | None = None) -> dict:
        self.calls.append(("POST", path, data))
        return {"status": "ok"}


def _as_client(fake: _FakeClient) -> LibreNMSClient:
    return cast(LibreNMSClient, fake)


@pytest.mark.asyncio
async def test_alert_template_reads_use_documented_endpoint():
    fake = _FakeClient()

    await _fetch_alert_templates(_as_client(fake))
    await _fetch_alert_template(_as_client(fake), 7)

    assert fake.calls == [
        ("GET", "alert_templates", None),
        ("GET", "alert_templates/7", None),
    ]


@pytest.mark.asyncio
async def test_alert_template_writes_use_post_endpoint():
    fake = _FakeClient()
    payload = {"template_id": 7, "name": "Services"}

    await _save_alert_template(_as_client(fake), payload)

    assert fake.calls == [("POST", "alert_templates", payload)]


def test_alert_template_payload_converts_legacy_fields_for_edit():
    payload = {
        "id": 7,
        "rules": [9, 35],
        "name": "Services",
    }

    normalized = _normalize_alert_template_payload(payload, editing=True)

    assert normalized == {
        "template_id": 7,
        "alert_rules": [9, 35],
        "name": "Services",
    }
    assert payload == {"id": 7, "rules": [9, 35], "name": "Services"}


def test_alert_template_payload_prefers_documented_fields():
    normalized = _normalize_alert_template_payload(
        {
            "id": 1,
            "template_id": 7,
            "rules": [1],
            "alert_rules": [9, 35],
        },
        editing=True,
    )

    assert normalized == {
        "template_id": 7,
        "alert_rules": [9, 35],
    }
