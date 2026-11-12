import asyncio

import FSM.fsm as FSM

from mavsdk.asyncio.plugins.telemetry import TelemetryAsync

"""

telemetry module
for retrieving and tracking the drone's telemetry information
mainly used for health checks and monitoring the drone's state

"""

class Telemetry:
    def __init__(self, drone):
        self.drone = drone
        self.telemetry = TelemetryAsync(drone)

    async def tsa_precheck(self):
        """Perform TSA preflight check"""
        print("TSA preflight check...") # im so dead why did it do this inline suggestion

        # keep asking for health status until gps position is ok
        print("waiting for GPS position to be OK")
        try:
            await self.wait_for_gps()
            print("GPS position OK")
    
        except asyncio.TimeoutError:
            print("timed out waiting for GPS/home position")
            return None
    
        except Exception as error:
            print(f"telemetry health check failed: {error}")
            return None
        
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
        """Returns True if the drone is armed, False otherwise."""
        return await self.telemetry.armed()

    async def is_in_air(self):
        """Returns True if the drone is currently flying/in the air."""
        return await self.telemetry.in_air()

    async def get_flight_mode(self):
        """Returns the current flight mode (HOLD, TAKEOFF, RTL, etc.)."""
        return await self.telemetry.flight_mode()