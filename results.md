| Design | C sim | Co-sim | Latency (cycles, co-sim) | Interval | Latency at 100 MHz | FPGA time / laptop 279 ns | Est. clock (ns) / Fmax | DSP | LUT | FF | BRAM_18K |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | PASS (acc 98.25%, err 1.9e-06) | Pass | 2266 | 2267 | 22.66 us | 81.22x | 7.016 / 142.5 MHz | 5 | 746 | 727 | 1 |
| e1_pipe | PASS (acc 98.25%, err 1.9e-06) | Pass | 169 | 170 | 1.69 us | 6.06x | 7.114 / 140.6 MHz | 150 | 11228 | 16456 | 0 |
| e2_tree | PASS (acc 98.25%, err 1.9e-06) | Pass | 57 | 58 | 0.57 us | 2.04x | 7.016 / 142.5 MHz | 150 | 11451 | 16536 | 0 |
| e2_tree_first | PASS (acc 98.25%, err 1.9e-06) | Pass | 108 | 109 | 1.08 us | 3.87x | 7.114 / 140.6 MHz | 150 | 11680 | 16603 | 0 |
| e3_fx16 | PASS (acc 98.25%, err 2.6e-02) | Pass | 11 | 12 | 0.11 us | 0.39x | 6.879 / 145.4 MHz | 37 | 1275 | 2051 | 0 |
| e3_fx16_first | PASS (acc 98.25%, err 2.6e-02) | Pass | 53 | 54 | 0.53 us | 1.90x | 6.879 / 145.4 MHz | 37 | 1779 | 2393 | 0 |
| e4_w10 | FAIL (acc 95.61%, err 1.7e+00) | - | (est 13) | - | 0.13 us | 0.47x | 6.865 / 145.7 MHz | 7 | 2778 | 1265 | 0 |
| e4_w12 | FAIL (acc 98.25%, err 4.2e-01) | - | (est 13) | - | 0.13 us | 0.47x | 6.713 / 149.0 MHz | 37 | 1116 | 1527 | 0 |
| e4_w14 | FAIL (acc 98.25%, err 1.0e-01) | - | (est 13) | - | 0.13 us | 0.47x | 6.725 / 148.7 MHz | 37 | 1182 | 1789 | 0 |
| e4_w6 | FAIL (acc 40.35%, err 1.3e+01) | - | (est 13) | - | 0.13 us | 0.47x | 7.237 / 138.2 MHz | 0 | 1659 | 731 | 0 |
| e4_w8 | FAIL (acc 93.86%, err 6.2e+00) | - | (est 13) | - | 0.13 us | 0.47x | 6.634 / 150.7 MHz | 6 | 2066 | 1001 | 0 |
| e5_w12a12 | PASS (acc 98.25%, err 3.6e-02) | Pass | 11 | 12 | 0.11 us | 0.39x | 6.716 / 148.9 MHz | 37 | 1346 | 1577 | 0 |
| ref_auto | PASS (acc 98.25%, err 1.9e-06) | Pass | 181 | 182 | 1.81 us | 6.49x | 7.114 / 140.6 MHz | 150 | 11243 | 16963 | 0 |
