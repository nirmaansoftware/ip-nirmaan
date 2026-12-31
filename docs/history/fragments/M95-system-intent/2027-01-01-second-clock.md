**A second clock (for S1).** A device may name another clock than the window's, in the
new preset `mcu32-dma-sim`. Its address does not change, and the header and the table
say which clock it has. The interrupt and DMA controllers cannot be moved. New kinds:
`apb_spi`, `apb_i2c`, `apb_watchdog` and `axi_dma`.
