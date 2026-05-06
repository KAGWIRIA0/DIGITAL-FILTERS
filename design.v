`timescale 1ns / 1ps

module Fir_Filter_Kaiser26 (
    input  wire                CLK,
    input  wire                RST,
    input  wire                ENABLE,
    input  wire signed [15:0]  input_data,
    output reg  signed [31:0]  output_data,
    output wire signed [15:0]  sampleT
);

    localparam N_TAPS  = 27;
    localparam Q_SHIFT = 15;

    // Coefficient ROM (Q15 signed, symmetric) 
    wire signed [15:0] b [0:N_TAPS-1];

    assign b[ 0] = 16'sh004A;  //     74  → +0.002256
    assign b[ 1] = 16'sh0000;  //      0  →  0.000000
    assign b[ 2] = 16'shFF29;  //   -215  → -0.006551
    assign b[ 3] = 16'sh0000;  //      0  →  0.000000
    assign b[ 4] = 16'sh01CF;  //    463  → +0.014118
    assign b[ 5] = 16'sh0000;  //      0  →  0.000000
    assign b[ 6] = 16'shFC91;  //   -879  → -0.026821
    assign b[ 7] = 16'sh0000;  //      0  →  0.000000
    assign b[ 8] = 16'sh0647;  //   1607  → +0.049048
    assign b[ 9] = 16'sh0000;  //      0  →  0.000000
    assign b[10] = 16'shF39E;  //  -3170  → -0.096733
    assign b[11] = 16'sh0000;  //      0  →  0.000000
    assign b[12] = 16'sh284E;  //  10318  → +0.314874
    assign b[13] = 16'sh3FF3;  //  16371  → +0.499613  ← centre tap
    assign b[14] = 16'sh284E;  //  10318  → +0.314874
    assign b[15] = 16'sh0000;  //      0  →  0.000000
    assign b[16] = 16'shF39E;  //  -3170  → -0.096733
    assign b[17] = 16'sh0000;  //      0  →  0.000000
    assign b[18] = 16'sh0647;  //   1607  → +0.049048
    assign b[19] = 16'sh0000;  //      0  →  0.000000
    assign b[20] = 16'shFC91;  //   -879  → -0.026821
    assign b[21] = 16'sh0000;  //      0  →  0.000000
    assign b[22] = 16'sh01CF;  //    463  → +0.014118
    assign b[23] = 16'sh0000;  //      0  →  0.000000
    assign b[24] = 16'shFF29;  //   -215  → -0.006551
    assign b[25] = 16'sh0000;  //      0  →  0.000000
    assign b[26] = 16'sh004A;  //     74  → +0.002256

    // ── Delay-line shift register (26 past samples) ───────────────────────
    reg signed [15:0] samples [0:N_TAPS-2];

    reg signed [47:0] acc_comb;
    integer j;

    always @(*) begin
        acc_comb = b[0] * input_data;
        for (j = 0; j < N_TAPS-1; j = j + 1)
            acc_comb = acc_comb + b[j+1] * samples[j];
    end

    integer i;

    always @(posedge CLK) begin
        if (RST) begin
            for (i = 0; i < N_TAPS-1; i = i + 1)
                samples[i] <= 16'sd0;
            output_data <= 32'sd0;
        end
        else if (ENABLE) begin
            // Register the combinational MAC result (Q15 de-scale)
            output_data <= acc_comb[46:15];  // 32 bits, sign-safe extraction

            // Advance shift register
            samples[0] <= input_data;
            for (i = 1; i < N_TAPS-1; i = i + 1)
                samples[i] <= samples[i-1];
        end
    end

    assign sampleT = samples[0];

endmodule