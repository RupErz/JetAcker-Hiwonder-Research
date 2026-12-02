# JetAcker Robot — System Analysis and AMCL Localization Study

Independent Study, Fall 2026 — Nghia (Rupert) Vu, Arkansas State University
Research supervisor: Dr. Dong Hoon Kim · Independent Study: Dr. Qualls

This repository holds the code, logs, maps and recorded data behind my technical report on the
Hiwonder JetAcker robot (Jetson Orin Nano, ROS 2 Humble, Nav2, SLAMTEC A1 lidar, Ackermann steering).

## What's here

| Path | Contents |
| --- | --- |
| `my_work/` | Programs run on the robot: `smart_avoid.py`, `safe_follow.py`, `yolo_only.launch.py`, `distance_log.py`, `lidar_check.py`, `save_frames.py` |
| `amcl/` | AMCL loggers (`amcl_logger.py`, `amcl_logger2.py`, `amcl_logger3.py`) |
| `maps/` | SLAM maps, plus `multi_route.py`, `block_demo.py`, `compare.py`, `test_rule.py` |
| `sim/` | Python particle-filter simulation, `ASSUMPTIONS.md`, tests, results and figures |
| `logs/` | CSV and text logs from every test |
| `bags/drive1/` | 164 s recorded drive (/scan, /odom, /tf, /tf_static) used for the compute measurement |
| `frames/`, `frames_light/` | 20 robot-camera images used for the YOLO comparison |
| `docs/` | Test notes, simulation brief and plan |

Simulation summary: `sim/results/summary.md` (baseline 158/200 correct at 10 m; with the footprint check 192/200).

## Ground rules followed

- Hiwonder's code on the robot (`~/ros2_ws`) was never modified. My programs ran from `~/my_work` on the robot
  and were developed and versioned here.
- Every result in the report is either measured on the robot or labeled as coming from source code or reasoning.

## Report

Technical report: `report/JetAcker_Technical_Report.pdf`
