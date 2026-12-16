"""The Modbus client must be built with the configured TCP port, not port 0."""

from unittest.mock import MagicMock

from WavinSentioModbus.SentioApi import ModbusType

from custom_components.wavinsentiomodbus import SentioApiHandler


def test_handler_passes_configured_port_and_slave_to_the_api():
    handler = SentioApiHandler(
        ModbusType.MODBUS_TCPIP.value, "192.168.4.102", 502, 3, 10, MagicMock()
    )

    assert handler._api.host == "192.168.4.102"
    assert handler._api.port == 502
    assert handler._api.Device_Id == 3
