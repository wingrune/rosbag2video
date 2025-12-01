import json
from rosbags.highlevel import AnyReader
from pathlib import Path
import cv2
from rosbags.image import message_to_cvimage
import sys
import os
import pickle
import tqdm

# Check command line arguments
if len(sys.argv) < 3:
    print("Usage: python scripts/parse_ros2_bag_media.py <datapath> <output_folder>")
    sys.exit(1)

datapath = Path(sys.argv[1])
output_folder = Path(sys.argv[2])
output_folder.mkdir(parents=True, exist_ok=True)  # Create folder if it doesn't exist

# Dictionary to track counts for each topic
topic_counts = {}

# Supported message types
IMAGE_TYPES = ["sensor_msgs/msg/CompressedImage", "/basler/image"]
ODOM_TYPE = "nav_msgs/msg/Odometry"
TF_TYPE = "tf2_msgs/msg/TFMessage"
TWIST_TYPE = "geometry_msgs/msg/Twist"
CAMERA_INFO_TYPE = "sensor_msgs/msg/CameraInfo"
POINTCLOUD_TYPE = "sensor_msgs/msg/PointCloud2"

def camera_info_to_dict(msg):
    """Convert CameraInfo message to a JSON-serializable dict (ROS 2)."""
    return {
        "header": {
            "stamp": {"sec": msg.header.stamp.sec, "nanosec": msg.header.stamp.nanosec},
            "frame_id": msg.header.frame_id,
        },
        "height": msg.height,
        "width": msg.width,
        "distortion_model": msg.distortion_model,
        "D": list(msg.D),
        "K": list(msg.K),
        "R": list(msg.R),
        "P": list(msg.P),
        "binning_x": msg.binning_x,
        "binning_y": msg.binning_y,
        "roi": {
            "x_offset": msg.roi.x_offset,
            "y_offset": msg.roi.y_offset,
            "height": msg.roi.height,
            "width": msg.roi.width,
            "do_rectify": msg.roi.do_rectify,
        },
    }

with AnyReader([datapath]) as reader:
    # Print topic and msgtype, initialize counts
    for connection in reader.connections:
        print(connection.topic, connection.msgtype)
        topic_counts[connection.topic] = 0

    for connection, timestamp, rawdata in tqdm.tqdm(reader.messages()):
        msg = reader.deserialize(rawdata, connection.msgtype)
        topic_folder = output_folder / connection.topic.strip('/').replace('/', '_')
        topic_folder.mkdir(parents=True, exist_ok=True)

        # Handle image topics
        if connection.msgtype.endswith("CompressedImage"):
            img = message_to_cvimage(msg, 'bgr8')
            count = topic_counts[connection.topic]
            cv2.imwrite(topic_folder / f"frame{count:06d}.png", img)
            topic_counts[connection.topic] += 1

        # Handle Odometry
        elif connection.msgtype == ODOM_TYPE:
            count = topic_counts[connection.topic]
            with open(topic_folder / f"odom{count:06d}.pkl", "wb") as f:
                pickle.dump(msg, f)
            topic_counts[connection.topic] += 1

        # Handle TFMessage
        elif connection.msgtype == TF_TYPE:
            count = topic_counts[connection.topic]
            with open(topic_folder / f"tf{count:06d}.pkl", "wb") as f:
                pickle.dump(msg, f)
            topic_counts[connection.topic] += 1

        # Handle Twist
        elif connection.msgtype == TWIST_TYPE:
            count = topic_counts[connection.topic]
            with open(topic_folder / f"twist{count:06d}.pkl", "wb") as f:
                pickle.dump(msg, f)
            topic_counts[connection.topic] += 1

        # Handle CameraInfo -> JSON
        elif connection.msgtype == CAMERA_INFO_TYPE:
            count = topic_counts[connection.topic]
            json_path = topic_folder / f"camerainfo{count:06d}.json"
            with open(json_path, "w") as f:
                json.dump(camera_info_to_dict(msg), f, indent=4)
            topic_counts[connection.topic] += 1

        # Handle PointCloud2
        elif connection.msgtype == POINTCLOUD_TYPE:
            count = topic_counts[connection.topic]
            with open(topic_folder / f"pointcloud{count:06d}.pkl", "wb") as f:
                pickle.dump(msg, f)
            topic_counts[connection.topic] += 1
