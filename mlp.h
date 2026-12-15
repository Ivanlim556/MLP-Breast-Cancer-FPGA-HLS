#pragma once

// MLP 30 -> 8 (ReLU) -> 1, breast-cancer classifier. Weights come from task1.py (mlp_params.h).
// Input: 30 standardised features (scaling is done on the host). Output: logit; malignant if > 0.
#define N_IN  30
#define N_HID 8

// Design switches (set with -D in run_hls.tcl):
//   VARIANT 0 baseline loops | 1 + PIPELINE/UNROLL/ARRAY_PARTITION | 2 + adder trees
//   FIXED   use ap_fixed instead of float;  DW = total bits of inputs and weights (default 16)
#ifndef VARIANT
#define VARIANT 0
#endif

#ifdef FIXED
#include "ap_fixed.h"
#ifndef DW
#define DW 16
#endif
// Integer bits from the measured ranges: |x| <= 11 -> 5 (+-16), |w| <= 1.08 -> 2 (+-2),
// sums and logit up to |66| -> 8 (+-128). Inputs and weights round and saturate when quantised;
// the accumulator cannot overflow (8 integer bits). AF = accumulator fractional bits: by default
// the input's (DW - 5, used in E3/E4); E5 sets it separately (-DAF=12).
#ifndef AF
#define AF (DW - 5)
#endif
typedef ap_fixed<DW, 5, AP_RND, AP_SAT> in_t;
typedef ap_fixed<DW, 2, AP_RND, AP_SAT> w_t;
typedef ap_fixed<AF + 8, 8>             acc_t;
#else
typedef float in_t;
typedef float w_t;
typedef float acc_t;
#endif

acc_t mlp(const in_t x[N_IN]);
