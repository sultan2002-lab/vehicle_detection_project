import cv2
from ultralytics import YOLO
import os
import signal
import sys
import csv
import datetime
import pytz
from database_manager import DatabaseManager

# Global variables for counting
vehicle_counts = {
    "car": 0,
    "bikes": 0, 
    "bus": 0,
    "truck": 0,
    "total": 0
}

# Track kiye hue vehicles ki IDs store karenge
tracked_vehicle_ids = set()

frame_count = 0
stop_processing = False
session_id = None  # Database session ID
db = None  # Database manager object

# Ctrl+C handle karne ke liye function
def signal_handler(sig, frame):
    global stop_processing
    print("\n⚠️ Processing stopped by user (Ctrl+C)")
    print("Saving final results...")
    stop_processing = True

signal.signal(signal.SIGINT, signal_handler)

# COCO class IDs for vehicles
vehicle_classes = {
    2: "car",
    3: "bikes", 
    5: "bus",
    7: "truck"
}

def show_final_results():
    """Display and save final results"""
    print("\n" + "="*60)
    print("FINAL ANALYSIS RESULTS")
    print("="*60)
    print(f"Total frames processed: {frame_count}")
    print("\n📊 Vehicle Type Breakdown:")
    print(f"  🚗 Cars: {vehicle_counts['car']}")
    print(f"  🏍️ Bikes: {vehicle_counts['bikes']}")
    print(f"  🚌 Buses: {vehicle_counts['bus']}")
    print(f"  🚚 Trucks: {vehicle_counts['truck']}")
    print(f"  ✅ TOTAL UNIQUE VEHICLES: {vehicle_counts['total']}")
    print(f"\n💾 Data saved to:")
    print(f"  - CSV file: ../results/vehicle_analysis.csv")
    if session_id:
        print(f"  - MySQL Database: Session ID #{session_id}")
    print("="*60)

print("="*60)
print("🚀 VEHICLE DETECTION with MySQL Integration")
print("="*60)

# ============================================
# STEP 1: DATABASE CONNECTION SETUP
# ============================================
print("\n📦 Step 1: Connecting to Database...")

# Database manager initialize karo
# ⚠️ IMPORTANT: Apna MySQL password yaha daal do!
db = DatabaseManager(
    host='localhost',
    user='mohdsultan',
    password='lucknow',  # ⚠️ APNA PASSWORD YAHA DAAL DO
    database='traffic_detection'
)

# Database se connect karo
#if not db.connect():
 #   print("❌ Database connection failed! Continuing without database...")
 #   db = None
#else:
 #   print("✅ Database connected successfully!")
if db.connect():
    cursor = db.connection.cursor()
    cursor.execute("SET time_zone = '+05:30'")
    cursor.close()
    print("✅ Timezone set to IST (India)")
else:
    print("❌ Database connection failed!")


# ============================================
# STEP 2: CSV FILE SETUP (Backup)
# ============================================
print("\n📦 Step 2: Setting up CSV export...")

csv_filename = "../results/vehicle_analysis.csv"
os.makedirs("../results", exist_ok=True)

# Create CSV file with headers
with open(csv_filename, 'w', newline='') as file:
    writer = csv.writer(file)
    writer.writerow(["Frame", "Timestamp", "New_Cars", "New_Bikes", 
                     "New_Buses", "New_Trucks", "Total_Unique_Vehicles", "Tracked_IDs_Count"])
print("✅ CSV file created!")

# ============================================
# STEP 3: LOAD YOLO MODEL
# ============================================
print("\n📦 Step 3: Loading YOLO model...")
model = YOLO('yolov8n.pt')
print("✅ Model loaded successfully!")

# ============================================
# STEP 4: OPEN VIDEO FILE
# ============================================
print("\n📦 Step 4: Opening video file...")
video_path = "../datasets/TEST.mp4"
cap = cv2.VideoCapture(video_path)

if not cap.isOpened():
    print("❌ Error: Could not open video file")
    if db:
        db.disconnect()
    sys.exit()

# Get video properties
fps = cap.get(cv2.CAP_PROP_FPS)
total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
duration = total_frames / fps if fps > 0 else 0
video_name = os.path.basename(video_path)

print(f"\n📹 Video Information:")
print(f"  File: {video_name}")
print(f"  FPS: {fps:.2f}")
print(f"  Total Frames: {total_frames}")
print(f"  Duration: {duration:.2f} seconds")

# Video speed control
delay = int(1000 / fps) if fps > 0 else 30
print(f"  Frame delay: {delay}ms (normal playback speed)")

# ============================================
# STEP 5: START DATABASE SESSION
# ============================================
print("\n📦 Step 5: Starting database session...")
if db:
    session_id = db.start_session(video_name, fps, duration)
    if session_id:
        print(f"✅ Session #{session_id} created in database!")
    else:
        print("⚠️ Failed to create database session, continuing anyway...")

print("\n" + "="*60)
print("▶️  PROCESSING STARTED")
print("="*60)
print("Press 'Q' to stop video or 'Ctrl+C' to see results\n")

# ============================================
# MAIN PROCESSING LOOP
# ============================================
try:
    while cap.isOpened() and not stop_processing:
        ret, frame = cap.read()
        
        if not ret:
            break
            
        frame_count += 1
        current_time = datetime.datetime.now().strftime("%H:%M:%S")
        new_vehicles_count = {"car": 0, "bikes": 0, "bus": 0, "truck": 0}

        # YOLOv8 tracking mode (har object ko unique ID milega)
        results = model.track(frame, persist=True, verbose=False)
        
        # Check if tracking IDs are available
        if results[0].boxes.id is not None:
            # Get boxes and track IDs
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
                        
                        # Track ID ko set me add karo
                        tracked_vehicle_ids.add(track_id)
                        
                        # Console output
                        print(f"🆕 Frame {frame_count}: New {vehicle_type.upper()} detected (ID: {track_id}) - Total: {vehicle_counts['total']}")
        
        # Write to CSV file (backup)
        with open(csv_filename, 'a', newline='') as file:
            writer = csv.writer(file)
            writer.writerow([
                frame_count,
                current_time,
                new_vehicles_count['car'],
                new_vehicles_count['bikes'],
                new_vehicles_count['bus'],
                new_vehicles_count['truck'],
                vehicle_counts['total'],
                len(tracked_vehicle_ids)
            ])
        
        # Display results with tracking info
        annotated_frame = results[0].plot()
        
        # Text overlay on frame
        y_offset = 30
        cv2.putText(annotated_frame, f"Frame: {frame_count}/{total_frames}", (10, y_offset), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        y_offset += 30
        
        cv2.putText(annotated_frame, "=== UNIQUE VEHICLES ===", (10, y_offset), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        y_offset += 25
        cv2.putText(annotated_frame, f"Cars: {vehicle_counts['car']}", (10, y_offset), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)
        y_offset += 25
        cv2.putText(annotated_frame, f"Bikes: {vehicle_counts['bikes']}", (10, y_offset), 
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
        
        # Database status
        if session_id:
            cv2.putText(annotated_frame, f"DB Session: #{session_id}", (10, y_offset), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        cv2.imshow('Vehicle Counting - Press Q to exit', annotated_frame)
        
        # Check for 'q' key press
        key = cv2.waitKey(delay) & 0xFF
        if key == ord('q'):
            print("\n⚠️ Video stopped by user (Q key)")
            break

except Exception as e:
    print(f"\n❌ Error occurred: {e}")
    import traceback
    traceback.print_exc()

finally:
    # ============================================
    # CLEANUP & SAVE RESULTS
    # ============================================
    print("\n🔄 Saving results...")
    
    # Update database session with final counts
    if db and session_id:
        print("💾 Updating database...")
        db.update_session(session_id, frame_count, vehicle_counts, 'completed')
        
        # Display session summary from database
        print("\n📊 Database Session Summary:")
        summary = db.get_session_summary(session_id)
        if summary:
            print(f"  Session ID: {summary['session_id']}")
            print(f"  Video: {summary['video_name']}")
            print(f"  Duration: {summary['video_duration']:.2f}s")
            print(f"  Total Vehicles: {summary['total_unique_vehicles']}")
        
        # Disconnect database
        db.disconnect()
    
    # Release video and close windows
    cap.release()
    cv2.destroyAllWindows()
    
    # Show final results
    show_final_results()
    
    print("\n✅ Processing completed successfully!")
    print("="*60)
