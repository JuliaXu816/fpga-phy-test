import yaml
import matplotlib.pyplot as plt
from drivers.fpga_driver import FPGAPHYDriver
driver = FPGAPHYDriver()
from channel_model.ber_theory import calculate_theoretical_ber
from .logger_config import setup_logger  
logger = setup_logger("SweepEngine")

def run_ber_sweep(modulation='BPSK', start_snr=0, end_snr=12, step=1):
    logger.info(f"Initializing {modulation} BER Sweep from {start_snr}dB to {end_snr}dB")
    
    snr_range = list(range(start_snr, end_snr + 1, step))
    measured_ber, theoretical_ber = [], []

    driver = FPGAPHYDriver()
    try:
        driver.connect()
        logger.info("Hardware connection established.")
    except Exception as e:
        logger.error(f"Failed to connect to hardware: {e}")
        raise

    for snr in snr_range:
        # Debug logs are great for detailed troubleshooting
        logger.debug(f"Testing SNR={snr}dB...")
        
        driver.write_config(modulation, snr)
        metrics = driver.read_metrics()
        current_ber = metrics['ber']
        
        theory_ber = calculate_theoretical_ber(modulation, snr)
        
        measured_ber.append(current_ber)
        theoretical_ber.append(theory_ber)
        
        logger.info(f"SNR: {snr}dB | BER: {current_ber:.2e} | Target: {theory_ber:.2e}")

    return snr_range, measured_ber, theoretical_ber

def plot_results(snr_axis, measured, theory, modulation):
    """Visualizes the BER waterfall curve."""
    plt.figure(figsize=(10, 6))
    plt.semilogy(snr_axis, theory, 'b--', label='Theoretical (AWGN)')
    plt.semilogy(snr_axis, measured, 'ro-', label='Measured (Sim-FPGA)')
    
    plt.grid(True, which="both", ls="-", alpha=0.5)
    plt.xlabel('SNR (dB)')
    plt.ylabel('Bit Error Rate (BER)')
    plt.title(f'BER Performance Sweep - {modulation}')
    plt.legend()
    
    # Save the report
    plt.savefig('ber_sweep_result.png')
    print("\n[SUCCESS] Plot saved as 'ber_sweep_result.png'")
    plt.show()

if __name__ == "__main__":
    with open("config.yaml", "r") as f:
        config = yaml.safe_load(f)
    
    params = config['sweep_params']
    
    try:
        snr, ber_m, ber_t = run_ber_sweep(
            modulation=params['modulation'],
            start_snr=params['snr_start'],
            end_snr=params['snr_end'],
            step=params['snr_step']
        )
        plot_results(snr, ber_m, ber_t, params['modulation'])
        logger.info("Sweep completed successfully and plot generated.")
    except Exception as e:
        logger.critical(f"Sweep aborted due to unexpected error: {e}")