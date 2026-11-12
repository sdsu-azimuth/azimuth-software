import asyncio
import logging

from FSM.fsm import FSM

from flight.drone.telemetry import Telemetry
from flight.drone.actions import Action
from mavsdk.asyncio import Mavsdk, Configuration, ComponentType
from logs.logger import configure_logging

logger = logging.getLogger(__name__)

PIXHAWK_PORT = "udpin://0.0.0.0:14540"

async def connect():
    # configuration for ground station
    configuration = Configuration.create_with_component_type(ComponentType.GROUND_STATION)
    mavsdk_inst = Mavsdk(configuration)
    
    try:
        # add connection
        await mavsdk_inst.add_any_connection(PIXHAWK_PORT)
        logger.info("listening for connection on %s", PIXHAWK_PORT)

        # establish the drone connection
        drone = await mavsdk_inst.first_autopilot(timeout_s=5.0)
        if drone is None:
            logger.error("timed out: no drone found on %s", PIXHAWK_PORT)
            return None, None
        else:
            logger.info("drone connected")
            return mavsdk_inst, drone

    except Exception as e:
        logger.error("Connection failed: %s", e)
        return None, None

async def main():
    log_file = configure_logging("logs/flight_001")
    logger.info("Logging flight to %s", log_file)

    mavsdk_inst, drone = await connect()

    if drone is None:
        return

    action = Action(drone)
    telemetry = Telemetry(drone)
    mission = FSM(action, telemetry)

    try:
        ok = await telemetry.tsa_precheck()
        if not ok:
            logger.error("status bad")
            return
        
        logger.info("status healthy")
        await mission.run_missions()

    except KeyboardInterrupt:
        logger.info("Keyboard interrupt detected, returning home")
        await action.return_to_launch()

    finally:
        mavsdk_inst.destroy()

if __name__ == "__main__":
    asyncio.run(main())