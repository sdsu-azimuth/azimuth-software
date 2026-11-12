import asyncio
import yaml
from pathlib import Path

from mavsdk.asyncio.plugins.telemetry import TelemetryAsync
from mavsdk.asyncio.plugins.action import ActionAsync

PROJECT_DIR = Path(__file__).resolve().parent
CURRENT_FLIGHT_PATH = PROJECT_DIR.parent / "current_flight.yaml"

"""

finite state machine for managing the drone's behavior
i think maybe we might want to split up the fsms a little differently later
not sure yet

"""

class FSM:
    def __init__(self, drone):
        self.drone = drone
        self.telemetry = TelemetryAsync(drone)
        self.action = ActionAsync(drone)

    def load_current_missions(self):
        with CURRENT_FLIGHT_PATH.open("r") as file:
            current_flight = yaml.safe_load(file)

        catalog_path = Path(current_flight["mission_catalog"])

        with catalog_path.open("r") as file:
            catalog = yaml.safe_load(file)

        missions = []

        for mission_ref in current_flight["missions"]:
            mission_name = mission_ref["name"]
            states = catalog["missions"].get(mission_name)

            if states is None:
                raise ValueError(f"Unknown mission: {mission_name}")

            missions.append({
                "name": mission_name,
                "states": states,
            })

        return missions, current_flight

    async def execute_state(self, state_name):
        """handles the entry action and completion condition for a given state"""
        print(f"entering state: {state_name}")
        # Implement the logic to execute the entry action and check for completion condition

    async def handle_fallback(self, fallback_type):
        """executes the safe fallback varying case by case"""
        print(f"executing fallback: {fallback_type}")
        # Implement the logic to handle different fallback scenarios

    async def run_mission(self):
        missions, current_flight = self.load_current_missions()
        
        # run each mission in the current_flight.yaml
        for mission in missions:
            print(mission)
            # need to implement the logic to execute each state, check for completion, handle timeouts, and manage failure paths and fallbacks