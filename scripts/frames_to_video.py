import cv2
import os
import argparse
import tqdm

def frames_to_video(input_folder, output_video, fps=30):
    # Get all image files in the folder
    images = sorted([img for img in os.listdir(input_folder) 
                     if img.endswith((".png", ".jpg", ".jpeg"))])
    
    if not images:
        print("No images found in the folder.")
        return

    # Get frame dimensions from the first image
    first_frame = cv2.imread(os.path.join(input_folder, images[0]))
    height, width, layers = first_frame.shape
    size = (width, height)

    # Define the codec and create VideoWriter object
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')  # or 'XVID'
    out = cv2.VideoWriter(output_video, fourcc, fps, size)

    for image in tqdm.tqdm(images):
        img_path = os.path.join(input_folder, image)
        frame = cv2.imread(img_path)
        out.write(frame)

    out.release()
    print(f"Video saved to {output_video}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Convert frames to video")
    parser.add_argument("input_folder", type=str, help="Folder containing frames")
    parser.add_argument("output_video", type=str, help="Output video file path")
    parser.add_argument("--fps", type=int, default=30, help="Frames per second (default: 30)")
    args = parser.parse_args()

    frames_to_video(args.input_folder, args.output_video, args.fps)
