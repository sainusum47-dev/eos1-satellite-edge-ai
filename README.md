# 🛰️ EOS-1 — Autonomous Satellite Edge AI System

![Python](https://img.shields.io/badge/Python-3.11.9-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688)
![Streamlit](https://img.shields.io/badge/Streamlit-1.25+-FF4B4B)
![YOLOv8](https://img.shields.io/badge/YOLOv8-PyTorch-EE4C2C)
![OpenCV](https://img.shields.io/badge/OpenCV-Computer%20Vision-5C3EE8)

An end-to-end simulation of an autonomous Low Earth Orbit (LEO) satellite flight computer running edge AI for real-time terrain classification, object detection, priority scoring, and bandwidth-optimized downlinking.

---

## 🚨 Problem Statement

Earth Observation satellites capture gigabytes of high-resolution imagery every minute. However, **downlink radio bandwidth to ground stations is severely constrained and costly**. Transmitting uncompressed or low-priority images (e.g., plain fields, cloud cover) wastes critical orbital telemetry bandwidth.

---

## 💡 Solution: Onboard Edge AI Processing

**EOS-1** processes payload images directly on the simulated satellite flight computer *before* downlinking:

1. **Scene Classification:** Categorizes terrain using the EuroSAT satellite dataset.
2. **Target Object Detection:** Executes YOLOv8 to detect critical infrastructure and surface features.
3. **Priority & Decision Engine:** Evaluates priority scores (0–100) based on scene interest and detection counts.
4. **Bandwidth Optimization:** Automatically discards low-priority frames in orbit (0 KB downlinked) and dynamically compresses high-priority payload frames.

---

## 🏗️ Architecture & Technology Stack

The project uses a microservices client-server model communicating over REST API:

* **Satellite Flight Computer (`satellite/server.py`):** Built with **FastAPI**, serving as the onboard flight computer executing AI pipelines and hardware telemetry simulations.
* **Ground Station Command Center (`src/ground_station/client.py`):** Built with **Streamlit**, featuring real-time orbital pass loops, dark-mode telemetry gauges, GPS mapping, and bandwidth efficiency analytics.