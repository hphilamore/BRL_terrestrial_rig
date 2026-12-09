import nidaqmx
# import atiiaftt
import time
import numpy as np

# with nidaqmx.Task() as task:
#     print("NI-DAQmx driver accessible")

# -----------------------------
# Configuration
# -----------------------------

DAQ_DEVICE = "Dev1"
CALIBRATION_FILE = "FT12345.cal"

SAMPLE_RATE = 100  # Hz

# -----------------------------
# Initialise ATI sensor
# -----------------------------

# ft_sensor = atiiaftt.FTsensor()

# ft_sensor.createCalibration(CALIBRATION_FILE)

# -----------------------------
# Initialise NI DAQ
# -----------------------------

with nidaqmx.Task() as task:

    # Configure analogue input channels
    for i in range(6):
        task.ai_channels.add_ai_voltage_chan(
            f"{DAQ_DEVICE}/ai{i}"
        )

    # Read initial sensor voltage
    bias = task.read()

    print(bias)

    # # # Zero sensor
    # # ft_sensor.bias(baseline)

    print("Sensor zeroed. Starting measurements...")

    # -----------------------------
    # Continuous acquisition
    # -----------------------------

    try:
        while True:

            # Read voltages
            voltages_raw = task.read()

            # Apply bias 
            voltages_corrected = np.array([v - b for v,b in zip(voltages_raw, bias)])

            # print(voltages_corrected)

            # Convert to forces and torques
            # ft = ft_sensor.convertToFt(voltages)

            # Calibration FT81700 - Calibration SI-80-4
            user_axis = np.array([
                [-0.07498,  -0.04514,   0.92366,  13.00368,  -0.01967, -12.31034],
                [-0.64938, -14.66411,   0.51033,  7.44917,   0.24049,   7.12681],
                [22.03295,   0.53005,  21.12599,   0.58478,  21.93367,   0.44995],
                [-0.00356,  -0.15586,   0.31107,   0.08475,  -0.30271,   0.07182],
                [-0.36112,  -0.00491,   0.16034,  -0.13470,   0.18105,   0.13221],
                [-0.00623,  -0.17808,  -0.01121,  -0.18466,  -0.00441,  -0.17416],
            ])

            # Calibration FT81701 - Calibration SI-40-2
            user_axis = np.array([
                [-0.11704,  -0.06763,   0.87052,  12.44305,  -0.02749, -11.85219],
                [-0.68516, -14.56310,   0.39654,   7.07760,   0.23284,   6.84195],
                [21.17812,   0.58442,  20.26187,   0.51060,  21.16145,   0.42993],
                [-0.00402,  -0.15426,   0.29696,   0.08052,  -0.29227,   0.06810],
                [-0.34347,  -0.00582,   0.15824,  -0.12814,   0.17847,   0.12694],
                [-0.00689,  -0.18187,  -0.01078,  -0.17416,  -0.00542,  -0.16771]
            ])



            forces = np.dot(user_axis, voltages_corrected)

            Fx, Fy, Fz, Tx, Ty, Tz = forces

            print(
                f"F: {Fx:7.3f}, {Fy:7.3f}, {Fz:7.3f} N | "
                f"T: {Tx:7.3f}, {Ty:7.3f}, {Tz:7.3f} Nm"
            )

            time.sleep(1 / SAMPLE_RATE)
            # time.sleep(1)

    except KeyboardInterrupt:
        print("Measurement stopped")