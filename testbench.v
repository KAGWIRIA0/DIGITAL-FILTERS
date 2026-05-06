`timescale 1ns / 1ps

module fir_tb_kaiser26;
    localparam N_SAMPLES      = 159;
    localparam PIPELINE_FLUSH = 26;    // = filter order = N_TAPS - 1

    //  'reg' signals are driven by the testbench (inputs to DUT).
    reg         CLK;
    reg         RST;
    reg         ENABLE;
    reg  signed [15:0] input_data;  // current sample being fed to the filter
    reg  signed [15:0] data [0:N_SAMPLES-1];  // array holding all 159 pre-loaded samples

    //  'wire' signals are driven by the DUT (outputs we observe).
    wire signed [31:0] output_data;  //filtered result coming out of the DUT
    wire signed [15:0] sampleT; 

    Fir_Filter_Kaiser26 UUT (
        .CLK        (CLK),
        .RST        (RST),
        .ENABLE     (ENABLE),
        .input_data (input_data),
        .output_data(output_data),
        .sampleT    (sampleT)
    );

    always #10 CLK = ~CLK;
    integer k;      // loop counter for feeding samples
    integer FILE;   // file handle for saving output data

    initial begin
        $dumpfile("fir_wave_k26.vcd");
        $dumpvars(0, fir_tb_kaiser26);

        $readmemb("input_kaiser26.data", data);
        FILE = $fopen("save_k26.data", "w");

        CLK        = 1'b0;
        RST        = 1'b1;
        ENABLE     = 1'b0;
        input_data = 16'sd0;

        #40;
        RST    = 1'b0;    // deassert reset i.e DUT is now ready
        ENABLE = 1'b1;    // enable the filter

        input_data <= data[0];
        #20;   // wait one clock period


        for (k = 1; k < N_SAMPLES; k = k + 1) begin
            @(posedge CLK);
            $fdisplay(FILE, "%b", output_data);   // save 32-bit binary output
            input_data <= data[k];                 // load next sample
        end

        for (k = 0; k < PIPELINE_FLUSH; k = k + 1) begin
            @(posedge CLK);
            $fdisplay(FILE, "%b", output_data);   // capture flushed outputs
            input_data <= 16'sd0;                  // zero padding
        end
        
        $fclose(FILE);
        $display("Simulation complete. %0d outputs written to save_k26.data",
                 N_SAMPLES + PIPELINE_FLUSH);
        $finish;

    end // initial

endmodule