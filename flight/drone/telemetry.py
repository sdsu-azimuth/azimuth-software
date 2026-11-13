import asyncio
import logging

from mavsdk.asyncio.plugins.telemetry import TelemetryAsync

"""

telemetry module
for retrieving and tracking the drone's telemetry information
mainly used for health checks and monitoring the drone's state

"""

logger = logging.getLogger(__name__)

class Telemetry:
    def __init__(self, drone):
        self.drone = drone
        self.telemetry = TelemetryAsync(drone)

    async def tsa_precheck(self):
        """Perform TSA preflight check"""
        logger.info("starting TSA preflight check")
    
        # keep asking for health status until gps position is ok
        logger.info("waiting for GPS position to be OK")
        try:
            await asyncio.wait_for(self.wait_for_gps(), timeout=20)
            logger.info("GPS position OK")
            return True 
    
        except asyncio.TimeoutError:
            logger.error("timed out waiting for GPS/home position")
            return False
    
        except Exception as error:
            logger.error("telemetry health check failed: %s", error)
            return False
        
    async def wait_for_gps(self):
        while True:
            health = await self.telemetry.health()
            if health.is_global_position_ok and health.is_home_position_ok:
                return True
            await asyncio.sleep(1.0)

    async def get_battery_level(self):
        battery = await self.telemetry.battery()
        return battery.remaining_percent

    async def is_armed(self):
        return await self.telemetry.armed()

    async def is_in_air(self):
        return await self.telemetry.in_air()

    async def get_flight_mode(self):
        """Returns the current flight mode (HOLD, TAKEOFF, RTL, etc.)."""
        return await self.telemetry.flight_mode()

    async def get_position(self):
        """Returns the current GPS position of the drone including latitude, longitude, and altitude."""
        return await self.telemetry.position()

    async def get_home_position(self):
        return await self.telemetry.home()

    async def get_connection_state(self):
        return await self.telemetry.connection_state()

    async def get_landed_state(self):
        return await self.telemetry.landed_state()

    async def get_velocity(self):
        return await self.telemetry.velocity_ned()