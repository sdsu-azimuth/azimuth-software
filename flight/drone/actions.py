import asyncio
import logging

from mavsdk.asyncio.plugins.action import ActionAsync

"""
action module 
for anything that sends commands to change the drone's behavior or state

"""

logger = logging.getLogger(__name__)

class Action:
    def __init__(self, drone):
        self.drone = drone
        self.action = ActionAsync(drone)

    async def arm(self):
        """Arm the drone"""
        await self.action.arm()
        logger.info("Drone armed")

    async def disarm(self):
        """Disarm the drone"""
        await self.action.disarm()
        logger.info("Drone disarmed")

    async def takeoff(self):
        """Take off the drone"""
        await self.action.takeoff()
        logger.info("Drone taking off")

    async def land(self):
        """Land the drone"""
        await self.action.land()
        logger.info("Drone landing")

    async def return_to_launch(self):
        """Return to launch (RTL)"""
        await self.action.return_to_launch()
        logger.info("Returning to launch")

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
        logger.info(f"Moving to ({latitude}, {longitude})")


    """functions we should discuss adding"""
    #rotate x degrees

    #increase hight x amount
    
    #decrease hight x amount

    #move in x direction, y distance