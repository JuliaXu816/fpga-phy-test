// fpga/waveform_gen.v
// Module: waveform_gen
// Description: Simple Lookup Table (LUT) based Signal Generator for PHY Testing
module waveform_gen (
    input wire clk,           // System Clock
    input wire rst_n,         // Active Low Reset
    input wire [1:0] mod_sel, // 00: BPSK, 01: QPSK, 10: 16QAM
    input wire en,            // Enable signal
    output reg [15:0] i_out,  // In-phase component
    output reg [15:0] q_out   // Quadrature component
);

    // Simplified constellation mapping
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            i_out <= 16'd0;
            q_out <= 16'd0;
        end else if (en) begin
            case (mod_sel)
                2'b00: begin // BPSK (1 bit per symbol)
                    i_out <= 16'h7FFF; // +1
                    q_out <= 16'h0000; // 0
                end
                2'b01: begin // QPSK (2 bits per symbol)
                    i_out <= 16'h5A7E; // +0.707
                    q_out <= 16'h5A7E; // +0.707
                end
                default: begin
                    i_out <= 16'd0;
                    q_out <= 16'd0;
                end
            endcase
        end
    end

endmodule