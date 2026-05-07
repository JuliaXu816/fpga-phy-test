import os
import subprocess
import numpy as np
from .base_interface import BasePHYInterface

# -- Path configuration: update these two paths for your machine --
QUESTA_WORK_DIR = r"D:\intelFPGA_projects\phy_test\simulation\questa"
QUESTA_EXE      = r"D:\intelFPGA_download\questa_fse\win64\vsim.exe"

# Fixed paths matching $fopen paths in the testbench
STIMULUS_PATH  = r"D:\intelFPGA_projects\phy_test\input_stimulus.txt"
HW_OUTPUT_PATH = r"D:\intelFPGA_projects\phy_test\hw_output.txt"

# mod_sel binary encoding for waveform_gen.v
MOD_SEL = {
    'BPSK':  '00',
    'QPSK':  '01',
    '16QAM': '10',
}

# Ideal I/Q constellation points per modulation (16-bit unsigned hex)
IDEAL_CONSTELLATION = {
    'BPSK': [
        (0x7FFF, 0x0000),  # +1
        (0x8001, 0x0000),  # -1
    ],
    'QPSK': [
        (0x5A7E, 0x5A7E),  # (+,+)
        (0xA582, 0x5A7E),  # (-,+) 
        (0x5A7E, 0xA582),  # (+,-)
        (0xA582, 0xA582),  # (-,-)  
    ],
    '16QAM': [
        (0x7FFF, 0x7FFF),
        (0x8001, 0x7FFF),
        (0x7FFF, 0x8001),
        (0x8001, 0x8001),
    ],
}

# Number of symbols transmitted per SNR test point
NUM_SYMBOLS = 1000


class FPGAPHYDriver(BasePHYInterface):
    """
    Real FPGA simulation driver.

    Connects Python to QuestaSim by:
      1. Writing input_stimulus.txt with mod_sel values
      2. Invoking QuestaSim in batch mode to run the Verilog testbench
      3. Reading hw_output.txt for actual I/Q samples
      4. Computing BER by adding AWGN noise and performing nearest-neighbor decision
    """

    def __init__(self):
        self.modulation = 'BPSK'
        self.snr_db = 0
        self._i_out = []
        self._q_out = []
        self._tx_bits = []

    def connect(self):
        if not os.path.isdir(QUESTA_WORK_DIR):
            raise FileNotFoundError(f"QuestaSim work dir not found: {QUESTA_WORK_DIR}")
        if not os.path.isfile(QUESTA_EXE):
            raise FileNotFoundError(f"vsim.exe not found: {QUESTA_EXE}")
        print("[FPGA] Connected. QuestaSim paths verified.")

    def write_config(self, modulation, snr_db):
        self.modulation = modulation
        self.snr_db = snr_db
        print(f"[FPGA] Config: Modulation={modulation}, SNR={snr_db}dB")
        self._write_stimulus()
        self._run_questa()
        self._i_out, self._q_out = self._read_hw_output()

    def read_metrics(self):
        if not self._i_out:
            raise RuntimeError("No output available. Call write_config() first.")
        ber = self._calculate_ber(self._i_out, self._q_out)
        print(f"[FPGA] BER = {ber:.4e}")
        return {"ber": ber, "snr": self.snr_db}

    # -- Private helpers ------------------------------------------------------

    def _write_stimulus(self):
        """Write NUM_SYMBOLS lines of mod_sel binary code to input_stimulus.txt."""
        code = MOD_SEL[self.modulation]
        with open(STIMULUS_PATH, "w") as f:
            for _ in range(NUM_SYMBOLS):
                f.write(code + "\n")
        print(f"[FPGA] Stimulus written ({NUM_SYMBOLS} symbols) -> {STIMULUS_PATH}")

    def _run_questa(self):
        """Invoke QuestaSim in batch mode using a .do script."""
        do_script = os.path.join(QUESTA_WORK_DIR, "run_sim.do")

        with open(do_script, "w") as f:
            f.write("vlib work\n")
            f.write("vmap work work\n")
            f.write("vlog {D:/intelFPGA_projects/phy_test/waveform_gen.v} "
                    "{D:/intelFPGA_projects/phy_test/tb_waveform_gen.v}\n")
            f.write("vsim -c work.tb_waveform_gen\n")
            f.write("run -all\n")
            f.write("quit -f\n")

        cmd = [QUESTA_EXE, "-batch", "-do", do_script]
        print("[FPGA] Running QuestaSim simulation...")
        result = subprocess.run(
            cmd,
            cwd=QUESTA_WORK_DIR,
            capture_output=True,
            text=True,
            timeout=120,
        )
        if result.returncode != 0:
            print(result.stdout)
            print(result.stderr)
            raise RuntimeError("QuestaSim simulation failed.")
        print("[FPGA] Simulation complete.")

    def _read_hw_output(self):
        """Parse hw_output.txt: format is tx_bits, i_out, q_out"""
        i_list, q_list, tx_list = [], [], []
        with open(HW_OUTPUT_PATH, "r") as f:
            lines = f.readlines()

        for line in lines:
            line = line.strip()
            if not line:
                continue
            parts = line.split(",")
            if len(parts) == 3:
                tx_list.append(int(parts[0].strip(), 16))
                i_list.append(int(parts[1].strip(), 16))
                q_list.append(int(parts[2].strip(), 16))

        self._tx_bits = tx_list
        print(f"[FPGA] Parsed {len(i_list)} I/Q samples from hw_output.txt")
        return i_list, q_list

    def _calculate_ber(self, i_list, q_list):
        """
        Convert 16-bit unsigned to signed, add AWGN noise,
        then do nearest-neighbor decision to compute BER.
        """
        snr_linear = 10 ** (self.snr_db / 10.0)
        scale = 32767.0
        noise_std = scale / np.sqrt(snr_linear)

        ideal_points = IDEAL_CONSTELLATION[self.modulation]
        errors = 0
        total = len(i_list)

        def to_signed(val):
            """Convert 16-bit unsigned integer to signed."""
            if val >= 0x8000:
                return val - 0x10000
            return val

        # Convert ideal points to signed once
        ideal_signed = [(to_signed(ip), to_signed(qp)) for ip, qp in ideal_points]

        for i_val, q_val in zip(i_list, q_list):
            # Convert received samples to signed
            i_signed = to_signed(i_val)
            q_signed = to_signed(q_val)

            # Add Gaussian noise
            i_noisy = i_signed + np.random.normal(0, noise_std)
            q_noisy = q_signed + np.random.normal(0, noise_std)

            # Nearest-neighbor decision
            distances = [
                (i_noisy - ip) ** 2 + (q_noisy - qp) ** 2
                for ip, qp in ideal_signed
            ]
            closest_idx = int(np.argmin(distances))

            # Check if decision matches original transmitted point
            if ideal_points[closest_idx] != (i_val, q_val):
                errors += 1

        ber = errors / total if total > 0 else 1.0
        return max(ber, 1e-9)