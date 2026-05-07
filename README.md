# FPGA PHY Layer BER Test Framework

An automated test framework for validating PHY layer modulation performance using QuestaSim RTL simulation controlled by Python.

## Project Overview

This project implements an end-to-end BER (Bit Error Rate) measurement system that:
- Generates random modulation symbols in Verilog RTL using an LFSR
- Automates QuestaSim simulation via Python subprocess
- Injects AWGN noise and performs nearest-neighbor symbol detection in Python
- Sweeps SNR from 0–10 dB and plots BER waterfall curves against theoretical values
- Validates results automatically using pytest with HTML report generation

## System Architecture
Python (sweep_engine.py)
│
├── writes input_stimulus.txt (mod_sel per symbol)
│
▼
QuestaSim (tb_waveform_gen.v)
│
├── LFSR-based random symbol generation
├── Constellation mapping (BPSK / QPSK / 16QAM)
└── writes hw_output.txt (tx_bits, I, Q per symbol)
│
▼
Python (fpga_driver.py)
│
├── AWGN noise injection (scaled by SNR)
├── Nearest-neighbor decision
└── BER calculation vs theoretical AWGN curve
│
▼
pytest + HTML report

## Supported Modulations

| Modulation | Bits/Symbol | Constellation Points |
|------------|-------------|----------------------|
| BPSK       | 1           | 2                    |
| QPSK       | 2           | 4                    |
| 16QAM      | 4           | 16                   |

## Project Structure
fpga_phy_test/
├── drivers/
│   ├── fpga_driver.py       # Real FPGA sim driver (QuestaSim)
│   ├── sim_driver.py        # Software-only mock driver
│   └── base_interface.py    # Abstract base class
├── control/
│   ├── sweep_engine.py      # SNR sweep orchestration + plotting
│   └── logger_config.py     # Logging setup
├── channel_model/
│   └── ber_theory.py        # Theoretical BER calculations
├── fpga/
│   ├── waveform_gen.v       # RTL: LFSR + constellation mapper
│   └── tb_waveform_gen.v    # Testbench: file I/O stimulus
├── tests/
│   ├── test_ber_sweep.py    # pytest validation tests
│   └── conftest.py          # HTML report hooks
├── reports/                 # Generated HTML test reports
├── pytest.ini
└── config.yaml

## Requirements

- Python 3.10+
- QuestaSim (Questa Intel Starter FPGA Edition)
- Quartus Prime Lite
- Python packages:
numpy
matplotlib
pytest
pytest-html
pyyaml

Install dependencies:
```bash
pip install numpy matplotlib pytest pytest-html pyyaml
```

## Setup

1. Clone the repository:
```bash
git clone https://github.com/JuliaXu816/fpga-phy-test.git
cd fpga-phy-test
```

2. Update paths in `drivers/fpga_driver.py`:
```python
QUESTA_WORK_DIR = r"path\to\questa\work\directory"
QUESTA_EXE      = r"path\to\questa_fse\win64\vsim.exe"
STIMULUS_PATH   = r"path\to\input_stimulus.txt"
HW_OUTPUT_PATH  = r"path\to\hw_output.txt"
```

3. Compile RTL in Quartus Prime and ensure `waveform_gen.v` synthesizes cleanly.

## Running the Tests

```bash
pytest tests/test_ber_sweep.py -v --html=reports/test_report.html --self-contained-html
```

Expected output:
tests/test_ber_sweep.py::test_bpsk_ber_performance   PASSED
tests/test_ber_sweep.py::test_modulation_supported   PASSED
2 passed in 7.51s

## Running a Manual BER Sweep

```python
from control.sweep_engine import run_ber_sweep, plot_results

snr, ber_m, ber_t = run_ber_sweep(modulation='BPSK', start_snr=0, end_snr=10, step=1)
plot_results(snr, ber_m, ber_t, 'BPSK')
```

## Results

BER waterfall curves showing measured vs theoretical AWGN performance:

![BER Sweep Result](ber_sweep_result.png)

## Key Technical Details

**RTL (waveform_gen.v)**
- 8-bit LFSR with polynomial x⁸ + x⁶ + x⁵ + x⁴ + 1
- Gray-coded constellation mapping for BPSK/QPSK/16QAM
- 16-bit fixed-point I/Q output

**Python BER Calculation**
- 16-bit unsigned to signed conversion
- AWGN noise standard deviation: `σ = A / sqrt(SNR_linear)` where A = 32767
- Nearest-neighbor Euclidean distance decision
- BER floor at 1e-9 for log-scale plotting

## Tools Used

- Quartus Prime Lite 23.1
- QuestaSim Intel Starter FPGA Edition 2023.3
- Python 3.14
- pytest 9.0