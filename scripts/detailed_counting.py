import cv2
from ultralytics import YOLO
import os
import signal
import sys
import csv
import datetime
from collections import defaultdict

# Global variables for counting
vehicle_counts = {
    "car": 0,
    "motorcycle": 0, 
    "bus": 0,
    "truck": 0,
    "total": 0
}

# Track kiye hue vehicles ki IDs store karenge
tracked_vehicle_ids = set()

frame_count = 0
stop_processing = False

# Ctrl+C handle karne ke liye function
def signal_handler(sig, frame):
    global stop_processing
    print("\nProcessing stopped by user (Ctrl+C)")
    print("Saving final results...")
    stop_processing = True

signal.signal(signal.SIGINT, signal_handler)

# COCO class IDs for vehicles
vehicle_classes = {
    2: "car",
    3: "motorcycle", 
    5: "bus",
    7: "truck"
}

def show_final_results():
    print("\n" + "="*50)
    print("FINAL ANALYSIS RESULTS:")
    print("="*50)
    print(f"Total frames processed: {frame_count}")
    print("\nVehicle Type Breakdown:")
    print(f"  Cars: {vehicle_counts['car']}")
    print(f"  Motorcycles: {vehicle_counts['motorcycle']}")
    print(f"  Buses: {vehicle_counts['bus']}")
    print(f"  Trucks: {vehicle_counts['truck']}")
    print(f"  TOTAL UNIQUE VEHICLES: {vehicle_counts['total']}")
    print(f"\nData saved to CSV file")
    print("="*50)

print("Starting Vehicle Detection with Object Tracking")
print("="*50)

# CSV file setup
csv_filename = "../results/vehicle_analysis.csv"
os.makedirs("../results", exist_ok=True)

# Create CSV file with headers
with open(csv_filename, 'w', newline='') as file:
    writer = csv.writer(file)
    writer.writerow(["Frame", "Timestamp", "New_Cars", "New_Motorcycles", "New_Buses", 
                     "New_Trucks", "Total_Unique_Vehicles", "Tracked_IDs_Count"])
print("CSV file created for data storage")

# Load YOLOv8 model
model = YOLO('yolov8n.pt')
print("Model loaded successfully")

# Video file path
video_path = "../datasets/TEST.mp4"

# Open video file
cap = cv2.VideoCapture(video_path)

if not cap.isOpened():
    print("Error: Could not open video file")
    sys.exit()

# Get video properties
fps = cap.get(cv2.CAP_PROP_FPS)
total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
duration = total_frames / fps if fps > 0 else 0

print(f"\nVideo Information:")
print(f"  FPS: {fps:.2f}")
print(f"  Total Frames: {total_frames}")
print(f"  Duration: {duration:.2f} seconds")

# Video speed control - Normal speed ke liye delay set karo
delay = int(1000 / fps) if fps > 0 else 30
print(f"  Frame delay: {delay}ms (for normal playback speed)")

print("\n" + "="*50)
print("Press 'Q' to stop video or 'Ctrl+C' to see results")
print("="*50 + "\n")

try:
    while cap.isOpened() and not stop_processing:
        ret, frame = cap.read()
        
        if not ret:
            break
            
        frame_count += 1
        current_time = datetime.datetime.now().strftime("%H:%M:%S")
        new_vehicles_count = {"car": 0, "motorcycle": 0, "bus": 0, "truck": 0}

        # YOLOv8 tracking mode use karenge (persist=True tracks objects)
        # Track method automatically har object ko unique ID deta hai
        results = model.track(frame, persist=True, verbose=False)
        
        # Check if tracking IDs are available
        if results[0].boxes.id is not None:
            # Get boxes and track IDs
            boxes = results[0].boxes.xyxy.cpu().numpy()
            track_ids = results[0].boxes.id.cpu().numpy().astype(int)
            class_ids = results[0].boxes.cls.cpu().numpy().astype(int)
            
            # Har detected object ko process karo
            for track_id, class_id in zip(track_ids, class_ids):
                # Check if it's a vehicle
                if class_id in vehicle_classes:
                    # Agar ye vehicle pehle count nahi hua hai
                    if track_id not in tracked_vehicle_ids:
                        vehicle_type = vehicle_classes[class_id]
                        
                        # Count increment karo
                        vehicle_counts[vehicle_type] += 1
                        vehicle_counts["total"] += 1
                        new_vehicles_count[vehicle_type] += 1
                        
                        # Track ID ko set me add karo (duplicate counting avoid karne ke liye)
                        tracked_vehicle_ids.add(track_id)
                        
                        print(f"Frame {frame_count}: New {vehicle_type} detected (ID: {track_id}) - Total: {vehicle_counts['total']}")
        
        # Write to CSV file
        with open(csv_filename, 'a', newline='') as file:
            writer = csv.writer(file)
            writer.writerow([
                frame_count,
                current_time,
                new_vehicles_count['car'],
                new_vehicles_count['motorcycle'],
                new_vehicles_count['bus'],
                new_vehicles_count['truck'],
                vehicle_counts['total'],
                len(tracked_vehicle_ids)
            ])
        
        # Display results with tracking info
        annotated_frame = results[0].plot()
        
        # Text overlay
        y_offset = 30
        cv2.putText(annotated_frame, f"Frame: {frame_count}/{total_frames}", (10, y_offset), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        y_offset += 30
        
        # Cumulative counts (total unique vehicles counted so far)
        cv2.putText(annotated_frame, "=== UNIQUE VEHICLES ===", (10, y_offset), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        y_offset += 25
        cv2.putText(annotated_frame, f"Cars: {vehicle_counts['car']}", (10, y_offset), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)
        y_offset += 25
        cv2.putText(annotated_frame, f"Bikes: {vehicle_counts['motorcycle']}", (10, y_offset), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        y_offset += 25
        cv2.putText(annotated_frame, f"Buses: {vehicle_counts['bus']}", (10, y_offset), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
        y_offset += 25
        cv2.putText(annotated_frame, f"Trucks: {vehicle_counts['truck']}", (10, y_offset), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        y_offset += 30
        
        # Total count with emphasis
        cv2.putText(annotated_frame, f"TOTAL: {vehicle_counts['total']}", (10, y_offset), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 3)
        y_offset += 30
        cv2.putText(annotated_frame, f"Tracked IDs: {len(tracked_vehicle_ids)}", (10, y_offset), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        cv2.imshow('Vehicle Counting - Press Q to exit', annotated_frame)
        
        # Check for 'q' key press with proper delay for normal speed
        key = cv2.waitKey(delay) & 0xFF
        if key == ord('q'):
            print("\nVideo stopped by user (Q key)")
            break

except Exception as e:
    print(f"\nError occurred: {e}")
    import traceback
    traceback.print_exc()

finally:
    # Cleanup
    cap.release()
    cv2.destroyAllWindows()
    show_final_results()
    print("\nProcessing completed successfully!")
