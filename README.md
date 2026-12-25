# Lane tracking with YOLOPv2

🇹🇷 [Türkçe oku](README.tr.md)

A Python script that finds the lanes in a camera image and calculates the steering angle needed to keep the vehicle centered in its lane. I wrote it in February 2024 for the **TEKNOFEST Robotaxi 2024** competition, where our team placed second in Türkiye.

## How it works

1. Each frame goes through a pretrained YOLOPv2 model, which returns a lane mask.
2. Two separate regions are selected in the lower half of the image, one for the left lane and one for the right.
3. If a region contains enough lane pixels, its centroid is calculated.
4. When both lanes are visible, the target point is the midpoint between them. When only one is visible, a fixed lateral offset is used.
5. The angle to the target point goes into a PID controller. The output is converted to a steering value between -1 and 1.

## What is mine and what is not

- **The YOLOPv2 model and the mask extraction functions** (`letterbox`, `lane_line_mask`, `driving_area_mask`, `show_seg_result`) were taken and adapted from [CAIC-AD/YOLOPv2](https://github.com/CAIC-AD/YOLOPv2) (MIT license).
- **The region selection and the target point, angle and steering calculations** are mine.

## Running it

```bash
pip install torch opencv-python numpy simple-pid
```

1. Download the [model file](https://github.com/CAIC-AD/YOLOPv2/releases/download/V0.0.1/yolopv2.pt).
2. Change the `weights` path in `pred.py`. `source = 0` opens the computer's camera; for a video, enter the file path.
3. Run `python pred.py`. Press `q` to quit.

## Known issues

- The PID object is recreated on every frame, so its integral and derivative terms do not remember previous frames.
- The steering value is calculated but not sent to the vehicle.
- The lane regions are fixed and must be adjusted again if the camera position changes.
- Accuracy and speed have not been measured yet.
