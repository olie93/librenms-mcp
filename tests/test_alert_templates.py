from librenms_mcp.tools.alerts import _normalize_alert_template_payload


def test_create_converts_legacy_rules():
    assert _normalize_alert_template_payload({"rules": []}, editing=False) == {
        "alert_rules": []
    }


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
