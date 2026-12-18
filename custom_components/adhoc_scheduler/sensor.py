"""Sensor platform for adhoc_scheduler."""

from __future__ import annotations

from homeassistant.components.sensor import SensorEntity, SensorEntityDescription
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import AdhocSchedulerConfigEntry
from .const import NAME
from .scheduler import Scheduler

PARALLEL_UPDATES = 0

ENTITY_DESCRIPTIONS = (
    SensorEntityDescription(
        key="actionsCount",
        name="Actions count",
        icon="mdi:format-quote-close",
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: AdhocSchedulerConfigEntry,
    async_add_devices: AddEntitiesCallback,
) -> None:
    """Set up the sensor platform."""
    async_add_devices(
        ActionsCountSensor(
            config_entry=entry,
            entity_description=entity_description,
            scheduler=entry.runtime_data,
        )
        for entity_description in ENTITY_DESCRIPTIONS
    )


class ActionsCountSensor(SensorEntity):
    """adhoc_scheduler Sensor class."""

    def __init__(
        self,
        config_entry: AdhocSchedulerConfigEntry,
        entity_description: SensorEntityDescription,
        scheduler: Scheduler,
    ) -> None:
        """Initialize the sensor class."""
        self.entity_description = entity_description
        self._config_entry = config_entry
        self._name = NAME
        self._attr_unique_id = f"{config_entry.entry_id}-sensor"
        self._scheduler: Scheduler = scheduler

    @property
    def native_value(self) -> int:
        """Return the native value of the sensor."""
        return len(self._scheduler.scheduled_actions)
