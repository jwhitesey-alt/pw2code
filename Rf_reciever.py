import serial
import time
import numpy as np
import matplotlib.pyplot as plt
 
 
plt.ion()
 
# ---------------------------------------------
# Beacon coordinates (must match your real setup)
# ---------------------------------------------
beacon_matrix = np.array([
    [5.86, 0], #872
    [0, 0], #870
    [5.86, 9.16], #868
    [0.18, 8.31] #865
])
 
 
 
# Precompute k = x^2 + y^2 for Pelka formulation
x = beacon_matrix[:, 0]
y = beacon_matrix[:, 1]
k = x**2 + y**2
 
# ---------------------------------------------
# Serial setup
# ---------------------------------------------
ser = serial.Serial('COM6', 115200)
time.sleep(2)
 
# Frequencies expected from Arduino
expected_freqs = [872, 870, 868, 865]
received = {}
 
print("Waiting for distances...")
 
# ---------------------------------------------
# Main loop: wait until all 4 distances received
# ---------------------------------------------
while True:
    if ser.in_waiting > 0:
        line = ser.readline().decode().strip()
 
        try:
           
            freq_str, dist_str = line.split(",")
            freq = int(freq_str.strip())
            dist = float(dist_str.strip())
        except ValueError:
            continue  # skip malformed lines
 
        received[freq] = dist
        #sorted_by_values = dict(sorted(employees.items(), key=lambda item: item[1]))
        received = dict(sorted(received.items(), key=lambda item: item[0], reverse=True))
        print("Received:", received)
 
        # Once all 4 distances are present, solve multilateration
        if all(f in received for f in expected_freqs):
 
            # Build distance vector d in correct order
            d = np.array([received[f] for f in expected_freqs])
 
            # ---------------------------------------------
            # Build A and b exactly like the simulation code
            # ---------------------------------------------
            A = np.zeros((len(d) - 1, 2))
            b = np.zeros(len(d) - 1)
 
            for i in range(1, len(d)):
                A[i - 1, :] = 2 * (beacon_matrix[i, :] - beacon_matrix[0, :])
                b[i - 1] = d[0]**2 - d[i]**2 + k[i] - k[0]
 
            # ---------------------------------------------
            # Solve least-squares position estimate
            # ---------------------------------------------
            r_est = np.linalg.inv(A.T @ A) @ A.T @ b
 
            x = beacon_matrix[:, 0]
            y = beacon_matrix[:, 1]
            frequencies = [872, 870, 868, 865]
 
            plt.figure(figsize=(6, 6))
            plt.scatter(x, y, s=120, marker='s')
 
            # Label each beacon with its frequency
            for (xi, yi, f) in zip(x, y, frequencies):
                plt.text(xi + 0.1, yi + 0.1, str(f), fontsize=12)
 
            plt.xlabel("X position [m]")
            plt.ylabel("Y position [m]")
            plt.title("Beacon Locations with Frequencies")
            plt.grid(True)
            plt.axis("equal")
 
 
 
            plt.scatter(r_est[0], r_est[1], s=150, c='red', marker='X', label='Estimated Receiver')
            print("\nEstimated position (x, y):", r_est)
            print("--------------------------------------\n")
            plt.draw()
            plt.pause(0.1)
            plt.show()
            # Reset for next batch if you want continuous tracking:
            received = {}