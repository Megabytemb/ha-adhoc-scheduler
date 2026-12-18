"""Tests for scheduler execution."""

from datetime import UTC, datetime
import logging
from unittest.mock import AsyncMock, Mock

import pytest

from custom_components.adhoc_scheduler.scheduler import Action, Scheduler
from homeassistant.helpers.script import Script


def _action(action_id: str, script: Script) -> Action:
    return Action(
        id=action_id,
        name="test action",
        script=script,
        action_conf={},
        fire_time=datetime.now(UTC),
        orig_context={"user_id": None},
    )


def _scheduler(action: Action) -> Scheduler:
    scheduler = object.__new__(Scheduler)
    scheduler.scheduled_actions = {action.id: action}
    scheduler.hass = Mock()
    scheduler._save_actions = AsyncMock()
    return scheduler


@pytest.mark.asyncio
async def test_execute_action_preserves_same_id_schedule() -> None:
    """Keep a same-ID action scheduled by the running script."""
    script = Mock(spec=Script)
    replacement_action = _action("same-id", Mock(spec=Script))
    scheduler = _scheduler(_action("same-id", script))

    async def reschedule(context) -> object:
        assert "same-id" not in scheduler.scheduled_actions
        assert scheduler._save_actions.await_count == 1
        scheduler.scheduled_actions["same-id"] = replacement_action
        return object()

    script.async_run = AsyncMock(side_effect=reschedule)

    await scheduler.execute_action(action=scheduler.scheduled_actions["same-id"])

    assert scheduler.scheduled_actions["same-id"] is replacement_action
    scheduler.hass.bus.async_fire.assert_called_once()


@pytest.mark.asyncio
async def test_execute_action_logs_script_failure(caplog) -> None:
    """Log script errors and don't report the action as executed."""
    script = Mock(spec=Script)
    script.async_run = AsyncMock(side_effect=RuntimeError("script failed"))
    action = _action("failed-id", script)
    scheduler = _scheduler(action)

    with caplog.at_level(
        logging.ERROR, logger="custom_components.adhoc_scheduler.scheduler"
    ):
        await scheduler.execute_action(action=action)

    assert "Failed running scheduled Script: failed-id:test action" in caplog.text
    assert "script failed" in caplog.text
    assert "failed-id" not in scheduler.scheduled_actions
    scheduler._save_actions.assert_awaited_once()
    scheduler.hass.bus.async_fire.assert_not_called()


@pytest.mark.asyncio
async def test_execute_action_warns_when_script_did_not_run(caplog) -> None:
    """Warn when Home Assistant declines to run the script."""
    script = Mock(spec=Script)
    script.async_run = AsyncMock(return_value=None)
    action = _action("skipped-id", script)
    scheduler = _scheduler(action)

    with caplog.at_level(
        logging.WARNING, logger="custom_components.adhoc_scheduler.scheduler"
    ):
        await scheduler.execute_action(action=action)

    assert "Scheduled Script did not run: skipped-id:test action" in caplog.text
    assert "skipped-id" not in scheduler.scheduled_actions
    scheduler.hass.bus.async_fire.assert_not_called()
