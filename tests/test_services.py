"""Tests for the send_value action."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any
from unittest.mock import patch

from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.util import dt as dt_util
import pytest

from custom_components.syncvita.const import DOMAIN

from .conftest import API, setup_integration

NOTIFY = "custom_components.syncvita.sender.persistent_notification.async_create"

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant
    from pytest_homeassistant_custom_component.common import MockConfigEntry
    from pytest_homeassistant_custom_component.test_util.aiohttp import (
        AiohttpClientMocker,
    )


async def test_send_value(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    mock_config_entry: MockConfigEntry,
) -> None:
    aioclient_mock.post(f"{API}/heart-rate", status=201, json={"success": True})
    await setup_integration(hass, mock_config_entry)
    await hass.services.async_call(
        DOMAIN,
        "send_value",
        {
            "config_entry_id": mock_config_entry.entry_id,
            "measure": "heart_rate",
            "value": 61.6,
            "measured_at": "2026-10-10T08:15:00+02:00",
        },
        blocking=True,
    )
    assert aioclient_mock.mock_calls[0][2] == {
        "bpm": 62,
        "date": "2026-10-10",
        "time": "08:15:00",
    }


async def test_send_value_naive_time_is_local(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    mock_config_entry: MockConfigEntry,
) -> None:
    aioclient_mock.post(f"{API}/weight", status=201, json={"success": True})
    await setup_integration(hass, mock_config_entry)
    await hass.services.async_call(
        DOMAIN,
        "send_value",
        {
            "config_entry_id": mock_config_entry.entry_id,
            "measure": "weight",
            "value": 80.4,
            "measured_at": "2026-10-10 07:00:00",
        },
        blocking=True,
    )
    assert aioclient_mock.mock_calls[0][2]["time"] == "07:00:00"


async def test_send_value_out_of_range(
    hass: HomeAssistant, mock_config_entry: MockConfigEntry
) -> None:
    await setup_integration(hass, mock_config_entry)
    with pytest.raises(ServiceValidationError) as exc_info:
        await hass.services.async_call(
            DOMAIN,
            "send_value",
            {
                "config_entry_id": mock_config_entry.entry_id,
                "measure": "heart_rate",
                "value": 400,
            },
            blocking=True,
        )
    assert exc_info.value.translation_key == "out_of_range"


async def test_send_value_unknown_entry(
    hass: HomeAssistant, mock_config_entry: MockConfigEntry
) -> None:
    await setup_integration(hass, mock_config_entry)
    with pytest.raises(ServiceValidationError) as exc_info:
        await hass.services.async_call(
            DOMAIN,
            "send_value",
            {"config_entry_id": "nope", "measure": "weight", "value": 80},
            blocking=True,
        )
    assert exc_info.value.translation_key == "entry_not_loaded"


async def test_send_value_rejected_by_api_raises(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    mock_config_entry: MockConfigEntry,
    caplog: pytest.LogCaptureFixture,
) -> None:
    aioclient_mock.post(
        f"{API}/heart-rate",
        status=400,
        json={
            "success": False,
            "error": {"code": "VALIDATION_ERROR", "message": "date in the future"},
        },
    )
    await setup_integration(hass, mock_config_entry)
    caplog.clear()
    with (
        patch(NOTIFY) as notify,
        caplog.at_level(logging.WARNING),
        pytest.raises(HomeAssistantError) as exc_info,
    ):
        await hass.services.async_call(
            DOMAIN,
            "send_value",
            {
                "config_entry_id": mock_config_entry.entry_id,
                "measure": "heart_rate",
                "value": 61,
            },
            blocking=True,
        )
    assert not isinstance(exc_info.value, ServiceValidationError)
    assert exc_info.value.translation_key == "value_rejected"
    assert str(exc_info.value) == "Syncvita rejected the value: date in the future"
    # The exception is the report: no notification, no second report in the log.
    notify.assert_not_called()
    assert not [
        r for r in caplog.records if r.name.startswith("custom_components.syncvita")
    ]
    runtime = mock_config_entry.runtime_data
    assert runtime.store.queue == []
    assert runtime.sender.last_error == "date in the future"


async def test_send_value_is_queued_without_error_when_unreachable(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    mock_config_entry: MockConfigEntry,
) -> None:
    aioclient_mock.post(f"{API}/weight", status=502, text="Bad Gateway")
    await setup_integration(hass, mock_config_entry)
    await hass.services.async_call(
        DOMAIN,
        "send_value",
        {
            "config_entry_id": mock_config_entry.entry_id,
            "measure": "weight",
            "value": 80.4,
        },
        blocking=True,
    )
    assert len(mock_config_entry.runtime_data.store.queue) == 1


async def test_send_value_succeeds_although_the_queue_still_fails(
    hass: HomeAssistant,
    aioclient_mock: AiohttpClientMocker,
    mock_config_entry: MockConfigEntry,
    hass_storage: dict[str, Any],
) -> None:
    hass_storage[f"{DOMAIN}.{mock_config_entry.entry_id}"] = {
        "version": 1,
        "minor_version": 1,
        "key": f"{DOMAIN}.{mock_config_entry.entry_id}",
        "data": {
            "queue": [
                {
                    "source": "sensor.scale_weight",
                    "key": "a",
                    "measure": "weight",
                    "measured_at": dt_util.utcnow().isoformat(),
                    "date": "2026-10-10",
                    "time": "08:00:00",
                    "values": {"weight": 80.5},
                }
            ]
        },
    }
    aioclient_mock.post(f"{API}/bulk", status=502, text="Bad Gateway")
    aioclient_mock.post(f"{API}/heart-rate", status=201, json={"success": True})
    await setup_integration(hass, mock_config_entry)
    await hass.services.async_call(
        DOMAIN,
        "send_value",
        {
            "config_entry_id": mock_config_entry.entry_id,
            "measure": "heart_rate",
            "value": 61,
        },
        blocking=True,
    )
    runtime = mock_config_entry.runtime_data
    assert runtime.store.sent_count == 1
    assert len(runtime.store.queue) == 1
