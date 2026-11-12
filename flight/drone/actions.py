import asyncio

from mavsdk.asyncio.plugins.action import ActionAsync

"""
action module 
for anything that sends commands to change the drone's behavior or state

"""

class Action:
    def __init__(self, drone):
        self.drone = drone
        self.action = ActionAsync(drone)

    async def arm(self):
        """Arm the drone"""
        await self.action.arm()
        print("Drone armed")

    async def disarm(self):
        """Disarm the drone"""
        await self.action.disarm()
        print("Drone disarmed")

    async def takeoff(self):
        """Take off the drone"""
        await self.action.takeoff()
        print("Drone taking off")

    async def land(self):
        """Land the drone"""
        await self.action.land()
        print("Drone landing")

    async def return_to_launch(self):
        """Return to launch (RTL)"""
        await self.action.return_to_launch()
        print("Returning to launch")

    async def move_to_coordinate(
        self,
        latitude: float,
        longitude: float,
        altitude: float,
        yaw: float,
    ):
        """
        Move to a GPS coordinate.
        yaw is in degrees, where:
            yaw=0: face north
            yaw=90: face east
            yaw=180: face south
            yaw=270: face west
            yaw=math.nan: maintain current yaw
        """
        await self.action.goto_location(
            latitude,
            longitude,
            altitude,
            yaw, 
        )
        print(f"Moving to ({latitude}, {longitude})")

    