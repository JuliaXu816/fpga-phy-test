from abc import ABC, abstractmethod

class BasePHYInterface(ABC):
    """
    Abstract Base Class for hardware interface.
    Defines the standard protocol for communication between Python and FPGA.
    """
    
    @abstractmethod
    def connect(self):
        """Establish connection with the hardware."""
        pass

    @abstractmethod
    def write_config(self, modulation, snr_db):
        """Write modulation type and SNR parameters to hardware registers."""
        pass

    @abstractmethod
    def read_metrics(self):
        """Read test metrics such as Bit Error Rate (BER) from hardware."""
        pass