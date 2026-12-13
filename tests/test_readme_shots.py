"""Draws the fork's README screenshot of the auto-switch screen in balance mode.

Skipped unless CSWAP_README_SHOTS=1, so the normal suite never writes files:

    CSWAP_README_SHOTS=1 uv run pytest tests/test_readme_shots.py

It runs under the suite's temporary home with made-up accounts, so no real login, email or token count can appear.
Writes assets/auto-balance.svg.
"""

import os
from dataclasses import replace as dc_replace
from pathlib import Path

import pytest

from tests.test_tui import FakeSwitcher, fake_engine, make_account, make_app, make_entry, settle  # noqa: F401 (fixture)

pytestmark = [
    pytest.mark.asyncio,
    pytest.mark.skipif(not os.environ.get("CSWAP_README_SHOTS"), reason="set CSWAP_README_SHOTS=1 to redraw"),
]

OUT = Path(__file__).resolve().parents[1] / "assets"


async def test_auto_balance_screenshot(tmp_path, fake_engine, monkeypatch):
    from claude_swap import settings as settings_mod

    real = settings_mod.load_settings
    monkeypatch.setattr(
        "claude_swap.tui.autoview.load_settings",
        lambda root: dc_replace(real(root), strategy="balance", threshold=75.0),
    )
    accounts = [
        make_account(1, active=True, email="work@example.com", entry=make_entry(82.0, 41.0)),
        make_account(2, email="side@example.com", entry=make_entry(18.0, 12.0)),
        make_account(3, email="lab@example.com", entry=make_entry(55.0, 70.0)),
        make_account(4, email="spare@example.com", entry=make_entry(3.0, 88.0)),
    ]
    app = make_app(FakeSwitcher(accounts, tmp_path))
    async with app.run_test(size=(110, 27)) as pilot:
        await settle(pilot)
        await pilot.press("g")
        await pilot.pause()
        await settle(pilot)
        app.save_screenshot(str(OUT / "auto-balance.svg"))
    assert (OUT / "auto-balance.svg").stat().st_size > 1000
