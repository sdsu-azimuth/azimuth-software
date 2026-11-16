#!/usr/bin/env python3
"""
First MAVSDK script: connect to PX4 SITL, arm, take off, hover, land.

Run PX4 first (e.g. `make px4_sitl gz_standard_vtol`), then:
    python3 first_flight.py
"""

import asyncio
from mavsdk import System


async def run():
    drone = System()

    # PX4's "Onboard" MAVLink channel (instance #1 in `mavlink status`)
    # sends to port 14540 - this is the port offboard software listens on.
    await drone.connect(system_address="udpin://0.0.0.0:14540")

    print("Waiting for drone to connect...")
    async for state in drone.core.connection_state():
        if state.is_connected:
            print("Connected to PX4!")
            break

    print("Waiting for a good position estimate...")
    async for health in drone.telemetry.health():
        if health.is_global_position_ok and health.is_home_position_ok:
            print("Position estimate OK")
            break

    await drone.action.set_takeoff_altitude(10.0)  # meters

    print("Arming...")
    await drone.action.arm()

    print("Taking off...")
    await drone.action.takeoff()

    # Print altitude for ~15 seconds while it climbs and hovers
    for _ in range(15):
        async for pos in drone.telemetry.position():
            print(f"  Altitude: {pos.relative_altitude_m:.1f} m")
            break
        await asyncio.sleep(1)

    print("Landing...")
    await drone.action.land()

    async for in_air in drone.telemetry.in_air():
        if not in_air:
            print("Landed!")
            break


if __name__ == "__main__":
    asyncio.run(run())
