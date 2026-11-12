# C-UASC Companion Computer Software

Software for the autonomous companion computer used by the C-UASC UAV team.
(This code will all be running on the jetson orin nano super)

This repository contains the computer-vision, mission-management, telemetry, and
ArduPilot communication systems running on the Jetson Orin Nano Super.

## System Architecture

The aircraft is divided into three major software and hardware repositories:

| Repository | Responsibility |
|---|---|
| CAD / Mechanical | Airframe, payload mechanisms, mounting, and mechanical design |
| ArduPilot / Flight Controller | Stabilization, motor control, GPS, IMU, altitude control, failsafes, and RTL |
| Companion Computer | Vision, mission logic, target localization, high-level navigation, telemetry, and MAVLink commands |

The companion computer communicates with the flight controller through MAVLink.
It does not directly control the motors or replace ArduPilot's flight-control
systems.

## Current Project Status

Current development is focused on:

- Testing lightweight vision models for onboard target detection
- Building a repeatable dataset preparation and model-training pipeline
- Testing object detection on drone imagery
- Measuring detection accuracy and inference speed
- Preparing models for deployment on the Jetson Orin Nano Super
- Developing the software architecture for autonomous C-UASC missions

## Mission Scope

The software is being developed around the following missions:

- Circuit Time Trial
- Object Localization
- Package Drop
- Package Recovery

Planned mission capabilities include:

- Detecting mission-relevant targets
- Identifying numbered objects
- Estimating target position using camera and aircraft telemetry
- Confirming detections across multiple frames
- Sending high-level commands through MAVLink
- Logging images, detections, GPS data, and mission state
- Returning safely to the launch point when a mission is complete
