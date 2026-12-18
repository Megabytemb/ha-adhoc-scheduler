"""Calendar platform for adhoc_scheduler."""
from __future__ import annotations

from datetime import datetime, timedelta

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .scheduler import Action, Scheduler

EVENT_DURATION = timedelta(minutes=1)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
):
    """Set up the calendar platform."""
    async_add_entities([AdhocSchedulerCalendar(entry, hass.data[DOMAIN]["scheduler"])])


def _to_event(action: Action) -> CalendarEvent:
    """Convert a scheduled action to a calendar event."""
    return CalendarEvent(
        start=action.fire_time,
        end=action.fire_time + EVENT_DURATION,
        summary=action.name,
        description=f"ID: {action.id}",
        uid=action.id,
    )


class AdhocSchedulerCalendar(CalendarEntity):
    """Calendar showing pending scheduled actions."""

    _attr_has_entity_name = True
    _attr_name = "Scheduled actions"
    _attr_icon = "mdi:calendar-clock"

    def __init__(self, config_entry: ConfigEntry, scheduler: Scheduler) -> None:
        """Initialize the calendar."""
        self._scheduler = scheduler
        self._attr_unique_id = f"{config_entry.entry_id}-calendar"

    async def async_added_to_hass(self) -> None:
        """Refresh the state whenever the scheduled actions change."""
        self.async_on_remove(self._scheduler.async_add_listener(self._handle_change))

    @callback
    def _handle_change(self) -> None:
        self.async_write_ha_state()

    @property
    def event(self) -> CalendarEvent | None:
        """Return the next upcoming scheduled action."""
        now = dt_util.utcnow()
        upcoming = [
            a
            for a in self._scheduler.scheduled_actions.values()
            if a.fire_time + EVENT_DURATION > now
        ]
        if not upcoming:
            return None
        return _to_event(min(upcoming, key=lambda a: a.fire_time))

    async def async_get_events(
        self, hass: HomeAssistant, start_date: datetime, end_date: datetime
    ) -> list[CalendarEvent]:
        """Return scheduled actions within the requested range."""
        events = [
            _to_event(a)
            for a in self._scheduler.scheduled_actions.values()
            if a.fire_time < end_date and a.fire_time + EVENT_DURATION > start_date
        ]
        return sorted(events, key=lambda e: e.start)
