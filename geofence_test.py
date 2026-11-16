#!/usr/bin/env python3
"""
Geofence test: draw a square fence around home, then deliberately fly
outside it and watch PX4 react (Return-to-Launch).

Run PX4 first (e.g. `make px4_sitl gz_standard_vtol`), then:
    python3 geofence_test.py

Requires: pip3 install "mavsdk<4"
"""

import asyncio
import math

from mavsdk import System
from mavsdk.geofence import Point, Polygon, FenceType, GeofenceData

FENCE_HALF_SIZE_M = 50    # fence is a 100 m x 100 m square centered on home
TARGET_DISTANCE_M = 100   # we'll try to fly this far north (outside the fence)
FLIGHT_ALT_M = 10         # meters above home

# GF_ACTION values: 0=None, 1=Warning, 2=Hold, 3=Return, 4=Terminate, 5=Land
GF_ACTION_RETURN = 3


def offset_latlon(lat, lon, north_m, east_m):
    """Shift a lat/lon by a distance in meters (fine for small distances)."""
    dlat = north_m / 111_111
    dlon = east_m / (111_111 * math.cos(math.radians(lat)))
    return lat + dlat, lon + dlon


async def print_flight_modes(drone):
    """Background task: print every time PX4 changes flight mode."""
    last = None
    async for mode in drone.telemetry.flight_mode():
        if mode != last:
            print(f"  [flight mode] {mode}")
            last = mode


async def run():
    drone = System()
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

    async for home in drone.telemetry.home():
        break
    print(f"Home: {home.latitude_deg:.6f}, {home.longitude_deg:.6f}")

    # --- Build a square fence around home ---
    h = FENCE_HALF_SIZE_M
    corners = [(h, -h), (h, h), (-h, h), (-h, -h)]  # (north, east) in meters
    points = [
        Point(*offset_latlon(home.latitude_deg, home.longitude_deg, n, e))
        for n, e in corners
    ]
    fence = Polygon(points, FenceType.INCLUSION)  # drone must stay INSIDE

    print(f"Uploading {2*h:.0f} m x {2*h:.0f} m geofence...")
    await drone.geofence.upload_geofence(GeofenceData(polygons=[fence], circles=[]))

    print("Setting breach action to Return-to-Launch (GF_ACTION=3)...")
    await drone.param.set_param_int("GF_ACTION", GF_ACTION_RETURN)

    mode_task = asyncio.create_task(print_flight_modes(drone))

    # --- Take off ---
    await drone.action.set_takeoff_altitude(FLIGHT_ALT_M)
    print("Arming...")
    await drone.action.arm()
    print("Taking off...")
    await drone.action.takeoff()
    await asyncio.sleep(12)

    # --- Fly toward a point OUTSIDE the fence ---
    target_lat, target_lon = offset_latlon(
        home.latitude_deg, home.longitude_deg, TARGET_DISTANCE_M, 0
    )
    target_alt = home.absolute_altitude_m + FLIGHT_ALT_M
    print(f"Flying {TARGET_DISTANCE_M} m north (fence edge is at {h} m)...")
    await drone.action.goto_location(target_lat, target_lon, target_alt, 0)

    # Print distance from home until PX4 brings it back down
    async def print_distance():
        async for pos in drone.telemetry.position():
            dn = (pos.latitude_deg - home.latitude_deg) * 111_111
            print(f"  {dn:6.1f} m north of home, alt {pos.relative_altitude_m:.1f} m")
            await asyncio.sleep(1)

    dist_task = asyncio.create_task(print_distance())

    async for in_air in drone.telemetry.in_air():
        if not in_air:
            break

    dist_task.cancel()
    mode_task.cancel()
    print("Landed. If the flight mode switched to RETURN_TO_LAUNCH near "
          f"{h} m, the geofence worked!")

    print("Clearing geofence...")
    await drone.geofence.clear_geofence()


if __name__ == "__main__":
    asyncio.run(run())
