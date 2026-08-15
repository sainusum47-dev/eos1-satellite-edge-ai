# 🛰️ EOS-1: Autonomous Edge AI Satellite Pipeline & Orbital Telemetry Control

An end-to-end embedded computer vision pipeline designed for resource-constrained Low Earth Orbit (LEO) satellites. This system executes on-satellite image classification and target detection using ONNX Runtime to prune low-priority telemetry before downlinking, saving up to 80%+ bandwidth.

## ⚙️ Architecture Stack
```mermaid
graph TD
    A[Satellite Earth Observation Sensor] --> B[Pre-processing & Normalization]
    B --> C[ONNX Runtime Engine - EuroSAT Model]
    C --> D{Priority Analysis Engine}
    D -- High Priority Scene --> E[Selective Downlink Transmission]
    D -- Low Priority Scene --> F[In-Orbit Data Discard]
    E --> G[Ground Station Telemetry Command Panel]