import asyncio
import logging
import yaml
from pathlib import Path

from telemetry import Telemetry
from actions import Action

REPO_ROOT = Path(__file__).resolve().parents[2]
CURRENT_FLIGHT_PATH = REPO_ROOT / "current_flight.yaml"

logger = logging.getLogger(__name__)

class Safety:
    def __init__(self, telemetry, action):
        self.telemetry = telemetry
        self.action = action

    # change threshold to idk
    async def is_battery_low(self, threshold=0.2):
        """Check if the battery level is below the specified threshold."""
        battery_level = await self.telemetry.get_battery_level()
        return battery_level <= threshold

    async def is_safe_to_continue_mission(self, battery_threshold=0.2):
        """Check if it's safe to continue the mission"""
        if await self.is_battery_low(battery_threshold):
            return False

        if await self.telemetry.get_connection_status() != "connected":
            logger.warning("Connection lost. Aborting mission.")
            return False

        if await self.telemetry.get_flight_mode() == "RETURN_TO_LAUNCH":
            logger.warning("Drone is returning to launch. Aborting mission.")
            return False


    async def abort_mission(self):
        """Abort the mission and return to launch."""
        logger.warning("Aborting mission due to safety concerns.")
        await self.action.return_to_launch()

    async def emergency_land(self):
        """Perform an emergency landing."""
        logger.warning("Performing emergency landing due to safety concerns.")
        try:
            in_air = await self.telemetry.is_in_air()
            if not in_air:
                logger.info("Drone is already on the ground. No need to land.")
                return True
            
            await self.action.land()
            await asyncio.wait_for(
                self._wait_until_landed(),
                timeout=30.0,  # Adjust the timeout as needed
            )
            return True
        
        except asyncio.TimeoutError:
            logger.error("Emergency landing timed out. Please check the drone's status.")
            return False

        except Exception as error:
            logger.error("Emergency landing failed: %s", error)
            return False

    async def _wait_until_landed(self):
        """Wait until the drone has landed."""
        while True:
            landed_state = await self.telemetry.get_landed_state()
            if landed_state == LandedState.ON_GROUND:
                logger.info("Drone has landed.")
                break
            await asyncio.sleep(1.0)

        return True

    def upload_geofence(self):
        """Upload a geofence to the drone."""
        # load yaml file coordinates
        with open(CURRENT_FLIGHT_PATH, "r") as f:
            geofence_data = yaml.safe_load(f)
        logger.info("Uploading geofence to the drone.")

    """
    is_battery_low()
    is_battery_critical()
    is_safe_to_continue_mission()
    is_too_high()
    is_too_far_from_home()
    has_mission_timed_out()
    should_abort_mission()
    handle_safety_violation()
    request_rtl()
    """