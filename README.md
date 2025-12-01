# ROS2 Toolkit for ITLP-Campus Outdoor

Tools to make the LVMem pipeline ROS-compatible, including support for the ITLP-Campus Outdoor dataset.

## Installation


```
conda create -n rosbag2video python=3.10
conda activate rosbag2video
pip install -r requirements.txt
```
## Usage

### 1. Data preparation

ITLP-Campus Outdoor bags were recorded in ROS1 so first we need to convert them to ROS2.

```bash
rosbags-convert --src data/2023-08-15-09-58-06_43.bag --dst data/2023-08-15-09-58-06_43/
```

### 2. Media extraction

This script processes a ROS 2 bag file and extracts messages from supported topics, saving them in a structured folder hierarchy within a specified output directory. Each topic is assigned its own folder, and messages are saved with per-topic sequential numbering. The script supports the following message types and stores them as described:
- Images (`sensor_msgs/msg/CompressedImage`): Extracted and saved as PNG files using OpenCV.
- Camera information (`sensor_msgs/msg/CameraInfo`): Converted to JSON format for easy inspection and stored per topic.
- Odometry (`nav_msgs/msg/Odometry`): Serialized using Python pickle for later loading and analysis.
- Transform messages (`tf2_msgs/msg/TFMessage`): Serialized using pickle.
- Velocity commands (`geometry_msgs/msg/Twist`): Serialized using pickle.
- Point clouds (`sensor_msgs/msg/PointCloud2`): Serialized using pickle.

The script automatically creates topic-specific folders, keeps independent counters for each topic, and provides a progress bar for monitoring the extraction process. This enables structured storage of multimodal sensor data from ROS 2 recordings for further analysis, visualization, or machine learning workflows.

Warning: For one bag of ITLP-Campus Outdoor this script will output ~5 Gb of data and running time is about several minutes.

```bash
# Extract all topics
python scripts/parse_ros2_bag_media.py data/2023-08-15-09-58-06_43/ ./data/2023-08-15-09-58-06_43_output_media/
```

### 3. Frames to video conversion.

Use this script to convert a folder with frames to one `.mp4` video that can be supplied to the rest of pipeline. It takes a folder of frames and converts them into a video using OpenCV. It assumes your frames are named in a way that sorts them in the correct order.

```bash
python scripts/frames_to_video.py path/to/frames output_video.mp4 --fps 25
```

This script:
- Automatically sorts frames
- Reads frame size from the first image
- Supports .png, .jpg, .jpeg formats
- Lets you set FPS
