import numpy as np
from scipy.special import erfc

def calculate_theoretical_ber(modulation, snr_db):
    """
    Calculate theoretical BER. 
    Supported: BPSK, QPSK, 16QAM
    """
    # --- 新加的逻辑：检查调制模式 ---
    supported_mods = ['BPSK', 'QPSK', '16QAM']
    if modulation.upper() not in supported_mods:
        raise ValueError(f"Modulation {modulation} is not supported. Use {supported_mods}")
    # ----------------------------

    snr_linear = 10**(snr_db / 10)
    
    if modulation.upper() in ['BPSK', 'QPSK']:
        ber = 0.5 * erfc(np.sqrt(snr_linear))
    else:
        # 16-QAM approximation
        ber = 0.5 * erfc(np.sqrt(snr_linear * 0.4))
    
    return max(ber, 1e-9)