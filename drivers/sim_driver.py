import time
import random
from .base_interface import BasePHYInterface
from channel_model.ber_theory import calculate_theoretical_ber

class SimPHYDriver(BasePHYInterface):
    """
    Simulation Driver: Mocks hardware behavior by returning
    theoretical BER with added random noise/jitter.
    """
    def __init__(self):
        self.modulation = 'BPSK'
        self.snr = 0

    def connect(self):
        print("Connecting to Virtual FPGA...")
        time.sleep(0.5)
        print("Connected successfully.")

    def write_config(self, modulation, snr_db):
        self.modulation = modulation
        self.snr = snr_db
        print(f"[SIM] Configured: Modulation={modulation}, SNR={snr_db}dB")

    def read_metrics(self):
        # Simulate real hardware measurement by adding 10% random variation to theory
        theory = calculate_theoretical_ber(self.modulation, self.snr)
        simulated_ber = theory * random.uniform(0.9, 1.1)
        return {"ber": simulated_ber, "snr": self.snr}