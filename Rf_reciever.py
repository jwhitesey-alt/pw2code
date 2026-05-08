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