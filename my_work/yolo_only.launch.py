# yolo_only.launch.py — starts ONLY the YOLOv5 detector.
# Copied from ~/ros2_ws/src/example/example/body_control/body_track.launch.py
# with depth_camera, controller and body_track removed, because those are
# either already running at boot (camera, controller) or would publish a
# second velocity command on /controller/cmd_vel (body_track).
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    yolov5_node = Node(
        package='example',
        executable='yolov5_node',
        output='screen',
        parameters=[{'classes': ["person", "bicycle", "car", "motorcycle", "airplane", "bus", "train", "truck", "boat", "traffic light",
            "fire hydrant", "stop sign", "parking meter", "bench", "bird", "cat", "dog", "horse", "sheep", "cow",
            "elephant", "bear", "zebra", "giraffe", "backpack", "umbrella", "handbag", "tie", "suitcase", "frisbee",
            "skis", "snowboard", "sports ball", "kite", "baseball bat", "baseball glove", "skateboard", "surfboard",
            "tennis racket", "bottle", "wine glass", "cup", "fork", "knife", "spoon", "bowl", "banana", "apple",
            "sandwich", "orange", "broccoli", "carrot", "hot dog", "pizza", "donut", "cake", "chair", "couch",
            "potted plant", "bed", "dining table", "toilet", "tv", "laptop", "mouse", "remote", "keyboard", "cell phone",
            "microwave", "oven", "toaster", "sink", "refrigerator", "book", "clock", "vase", "scissors", "teddy bear",
            "hair drier", "toothbrush"]}, {'use_depth': 'true', 'engine': 'yolov5s.engine', 'lib': 'libmyplugins.so', 'conf': 0.5}]
    )
    return LaunchDescription([yolov5_node])
