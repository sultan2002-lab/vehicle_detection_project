import pandas as pd
import matplotlib.pyplot as plt
import os

print("Starting Graph Generation from CSV Data")

# CSV file path
csv_file = "../results/vehicle_analysis.csv"

# Check if CSV file exists
if not os.path.exists(csv_file):
    print("Error: CSV file not found!")
    exit()

# Read CSV data
df = pd.read_csv(csv_file)
print("CSV data loaded successfully")
print(f"Total records: {len(df)}")

# Calculate total vehicles by type
total_cars = df['Cars'].sum()
total_buses = df['Buses'].sum()
total_trucks = df['Trucks'].sum()
total_motorcycles = df['Motorcycles'].sum()
total_vehicles = df['Total_Vehicles'].sum()

print("\nVehicle Summary:")
print(f"Cars: {total_cars}")
print(f"Buses: {total_buses}")
print(f"Trucks: {total_trucks}")
print(f"Motorcycles: {total_motorcycles}")
print(f"Total Vehicles: {total_vehicles}")

# Create graphs folder
os.makedirs("../results/graphs", exist_ok=True)

# 1. Pie Chart - Vehicle Type Distribution
plt.figure(figsize=(10, 6))
vehicle_types = ['Cars', 'Buses', 'Trucks', 'Motorcycles']
vehicle_counts = [total_cars, total_buses, total_trucks, total_motorcycles]
colors = ['#ff9999', '#66b3ff', '#99ff99', '#ffcc99']

plt.subplot(1, 2, 1)
plt.pie(vehicle_counts, labels=vehicle_types, colors=colors, autopct='%1.1f%%', startangle=90)
plt.title('Vehicle Type Distribution')

# 2. Bar Chart - Vehicle Count Comparison
plt.subplot(1, 2, 2)
plt.bar(vehicle_types, vehicle_counts, color=colors)
plt.title('Vehicle Count by Type')
plt.ylabel('Number of Vehicles')

plt.tight_layout()
plt.savefig('../results/graphs/vehicle_analysis.png', dpi=300, bbox_inches='tight')
print("\nGraphs saved successfully!")
print("Check: ../results/graphs/vehicle_analysis.png")

# Show the plot
plt.show()
