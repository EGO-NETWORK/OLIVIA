"""Structural checks for the OLIVIA game scaffold."""

import importlib
import unittest


MODULES = (
    "app.games.engine",
    "app.games.context",
    "app.games.domain.player",
    "app.games.domain.economy",
    "app.games.domain.transaction",
    "app.games.domain.inventory",
    "app.games.domain.vehicle",
    "app.games.domain.crime",
    "app.games.domain.bounty",
    "app.games.domain.lottery",
    "app.games.domain.ranking",
    "app.games.services.player_service",
    "app.games.services.economy_service",
    "app.games.services.inventory_service",
    "app.games.services.vehicle_service",
    "app.games.services.crime_service",
    "app.games.services.bounty_service",
    "app.games.services.lottery_service",
    "app.games.services.ranking_service",
    "app.games.repositories.player_repository",
    "app.games.repositories.economy_repository",
    "app.games.repositories.inventory_repository",
    "app.games.repositories.vehicle_repository",
    "app.games.repositories.crime_repository",
    "app.games.repositories.bounty_repository",
    "app.games.repositories.lottery_repository",
    "app.games.telegram.router",
    "app.games.telegram.keyboards",
    "app.games.telegram.panels",
    "app.games.telegram.handlers.account",
    "app.games.telegram.handlers.economy",
    "app.games.telegram.handlers.crime",
    "app.games.telegram.handlers.bounty",
    "app.games.telegram.handlers.shop",
    "app.games.telegram.handlers.garage",
    "app.games.telegram.handlers.ranking",
    "app.games.telegram.handlers.lottery",
    "app.games.media.catalog",
)


class GameStructureTests(unittest.TestCase):
    def test_game_modules_import(self):
        for module in MODULES:
            with self.subTest(module=module):
                importlib.import_module(module)


if __name__ == "__main__":
    unittest.main()
