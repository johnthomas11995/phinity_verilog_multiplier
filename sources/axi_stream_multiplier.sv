`timescale 1ns/1ps
module axi_stream_multiplier (
    input  wire        clk,
    input  wire        rst_n,
    // S_AXIS: Slave AXI Stream (inputs a, b)
    input  wire        s_axis_tvalid,
    output reg         s_axis_tready,
    input  wire [15:0] s_axis_tdata,
    // M_AXIS: Master AXI Stream (output product)
    output reg         m_axis_tvalid,
    input  wire        m_axis_tready,
    output reg  [15:0] m_axis_tdata
);
    wire [7:0] a = s_axis_tdata[7:0];
    wire [7:0] b = s_axis_tdata[15:8];

    reg [15:0] product_reg;
    reg        has_product;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            s_axis_tready <= 1'b1;
            m_axis_tvalid <= 1'b0;
            m_axis_tdata  <= 16'b0;
            product_reg   <= 16'b0;
            has_product   <= 1'b0;
        end else begin
            if (m_axis_tready && has_product) begin
                m_axis_tvalid <= 1'b1;
                m_axis_tdata  <= product_reg;
                has_product   <= 1'b0;
            end else if (m_axis_tready) begin
                m_axis_tvalid <= 1'b0;
            end

            if (s_axis_tvalid && s_axis_tready && !has_product) begin
                product_reg <= a * b;
                has_product <= 1'b1;
            end

            s_axis_tready <= !has_product;
        end
    end
endmodule
