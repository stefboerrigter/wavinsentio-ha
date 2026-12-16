"""Regression tests for the climate platform (issue #22 and universal setpoint)."""

import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from homeassistant.components.climate import HVACAction, HVACMode
from WavinSentioModbus.SentioTypes import SentioHeatingStates, SentioRoomMode

from custom_components.wavinsentiomodbus import climate


def _make_entity(heating_state, room_mode=SentioRoomMode.MANUAL):
    room = MagicMock()
    room.name = "Living"
    room.index = 1
    room.roomBlockingMode = None
    room.getRoomRelativeHumidity.return_value = 40
    room.getRoomSetpoint.return_value = 21.0
    room.getRoomActualTemperature.return_value = 20.0
    room.getRoomHeatingState.return_value = heating_state
    room.getRoomMode.return_value = room_mode

    dataservice = MagicMock()
    dataservice.coordinator = MagicMock()
    dataservice.coordinator.async_request_refresh = AsyncMock()
    dataservice.set_new_temperature = AsyncMock()
    dataservice.get_room.return_value = room

    hass = MagicMock()
    hass.async_add_executor_job = AsyncMock()

    with patch.object(climate, "persistent_notification", create=True):
        entity = climate.WavinSentioEntity(hass, room, dataservice)
    return entity, room, dataservice, hass


@pytest.mark.parametrize("state", list(SentioHeatingStates), ids=lambda s: s.name)
def test_every_heating_state_updates_without_error(state):
    entity, *_ = _make_entity(state)

    assert isinstance(entity.hvac_mode, HVACMode)


@pytest.mark.parametrize(
    ("state", "mode"),
    [
        (SentioHeatingStates.BLOCKED_HEATING, HVACMode.HEAT),
        (SentioHeatingStates.BLOCKED_COOLING, HVACMode.COOL),
    ],
    ids=lambda v: getattr(v, "name", v),
)
def test_blocked_states_keep_their_hvac_mode(state, mode):
    entity, *_ = _make_entity(state)

    assert entity.hvac_mode == mode


@pytest.mark.parametrize("state", list(SentioHeatingStates), ids=lambda s: s.name)
def test_every_heating_state_has_an_hvac_action(state):
    entity, *_ = _make_entity(state)

    assert isinstance(entity.hvac_action, HVACAction)


def test_set_temperature_in_schedule_keeps_the_room_mode():
    entity, _room, dataservice, hass = _make_entity(
        SentioHeatingStates.HEATING, room_mode=SentioRoomMode.SCHEDULE
    )
    assert entity.hvac_mode == HVACMode.AUTO

    asyncio.run(entity.async_set_temperature(temperature=22.5))

    dataservice.set_new_temperature.assert_awaited_once_with(1, 22.5)
    hass.async_add_executor_job.assert_not_called()
