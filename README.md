# Lane tracking with YOLOPv2

🇹🇷 [Türkçe oku](README.tr.md)

[![CI](https://github.com/Berat8777/YOLOPV2/actions/workflows/ci.yml/badge.svg)](https://github.com/Berat8777/YOLOPV2/actions/workflows/ci.yml)

A Python script that finds the lanes in a camera image and calculates the steering angle needed to keep the vehicle centered in its lane. I wrote it in February 2024 for the **TEKNOFEST Robotaxi 2024** competition, where our team placed second in Türkiye.

## How it works

1. Each frame goes through a pretrained YOLOPv2 model, which returns a lane mask.
2. Two separate regions are selected in the lower half of the image, one for the left lane and one for the right.
3. If a region contains enough lane pixels, its centroid is calculated.
4. When both lanes are visible, the target point is the midpoint between them. When only one is visible, a fixed lateral offset is used.
5. The angle to the target point goes into a PID controller. The output is converted to a steering value between -1 and 1.

## What is mine and what is not

- **The YOLOPv2 model and the mask extraction functions** (`letterbox`, `lane_line_mask`, `show_seg_result` in `pred.py`) were taken and adapted from [CAIC-AD/YOLOPv2](https://github.com/CAIC-AD/YOLOPv2) (MIT license).
- **The region selection and the target point, angle and steering calculations** in `lane.py` are mine.

## Running it

Download the [model file](https://github.com/CAIC-AD/YOLOPv2/releases/download/V0.0.1/yolopv2.pt) into this folder, then:

```bash
pip install -r requirements.txt

python pred.py                      # computer's camera
python pred.py --source road.mp4    # a video
python pred.py --source road.mp4 --output result.mp4 --no-window
```

Press `q` to quit. `python pred.py --help` lists every option. When no lane is visible, no steering value is produced.

## Known issues

- Only the proportional term of the PID controller is on by default (`--pid 1.8 0 0`). The integral and derivative gains have to be tuned on the vehicle or in simulation.
- The steering value is calculated but not sent to the vehicle.
- The lane regions are fixed and must be adjusted again if the camera position changes.
- Accuracy and speed have not been measured yet.
