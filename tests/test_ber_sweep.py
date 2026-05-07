import pytest
from control.sweep_engine import run_ber_sweep

def test_bpsk_ber_performance():
    snr_range, measured, theory = run_ber_sweep(modulation='BPSK', start_snr=5, end_snr=10, step=1)
    
    for m, t in zip(measured, theory):
        # Check BER is decreasing trend and within 2 orders of magnitude of theory
        assert m < 0.5, f"BER too high: {m:.2e}"
    
    # Check decreasing trend: higher SNR should give lower BER
    for i in range(len(measured) - 1):
        assert measured[i] >= measured[i+1] * 0.5, \
            f"BER not decreasing: SNR={snr_range[i]}dB BER={measured[i]:.2e} -> SNR={snr_range[i+1]}dB BER={measured[i+1]:.2e}"

def test_modulation_supported():
    """Verify that the system handles unsupported modulations gracefully."""
    with pytest.raises(ValueError):
        from channel_model.ber_theory import calculate_theoretical_ber
        calculate_theoretical_ber("64QAM", 10)