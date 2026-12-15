#include "mlp.h"
#include "mlp_params.h"

static_assert(N_LAYERS == 2 && DIM0 == N_IN && DIM1 == N_HID && DIM2 == 1,
              "mlp_params.h does not match mlp.h: rerun task1.py or update N_IN / N_HID");

#if VARIANT >= 2
// Balanced adder tree (E2): sums N values in log2(P) levels instead of a chain of N-1 additions.
// P is the next power of two >= N. The UNROLL pragmas are needed: inside a pipelined loop HLS
// unrolls everything anyway, but outside one (the output layer) the loops would otherwise run one
// addition at a time, and the inner bound s is not a constant until the outer loop is unrolled
// (first attempt, folders e2_tree_first / e3_fx16_first: about 40 extra cycles, unknown latency estimate).
template <int N, int P>
static acc_t tree_sum(const acc_t v[N])
{
#pragma HLS INLINE
	acc_t t[P];
#pragma HLS ARRAY_PARTITION variable=t complete
	for (int k = 0; k < N; k++) {
#pragma HLS UNROLL
		t[k] = v[k];
	}
	int n = N;                        // number of valid entries at this level
	for (int s = P / 2; s > 0; s /= 2) {
#pragma HLS UNROLL
		for (int k = 0; k < s; k++) {
#pragma HLS UNROLL
			if (k + s < n) t[k] += t[k + s];
		}
		if (n > s) n = s;
	}
	return t[0];
}
#endif

// Top-level function for HLS. VARIANT 0 is the straightforward baseline (no pragmas).
acc_t mlp(const in_t x[N_IN])
{
#if VARIANT >= 1
	// E1: 30 inputs and the weights of one neuron must be readable in the same cycle
#pragma HLS ARRAY_PARTITION variable=x complete
#pragma HLS ARRAY_PARTITION variable=W0 dim=1 complete
#pragma HLS ARRAY_PARTITION variable=W1 dim=1 complete
#endif
	acc_t h[N_HID];
#if VARIANT >= 1
#pragma HLS ARRAY_PARTITION variable=h complete
#endif

	// Hidden layer: h[j] = ReLU(B0[j] + sum_i x[i] * W0[i][j])
	HIDDEN: for (int j = 0; j < N_HID; j++) {
#if VARIANT >= 1
#pragma HLS PIPELINE II=1
#endif
#if VARIANT >= 2
		acc_t p[N_IN];
		HID_MUL: for (int i = 0; i < N_IN; i++) {
#pragma HLS UNROLL
			p[i] = x[i] * W0[i][j];
		}
		acc_t acc = (acc_t)B0[j] + tree_sum<N_IN, 32>(p);
#else
		acc_t acc = B0[j];
		HID_MAC: for (int i = 0; i < N_IN; i++) {
#if VARIANT >= 1
#pragma HLS UNROLL
#endif
			acc += x[i] * W0[i][j];
		}
#endif
		h[j] = acc > 0 ? acc : (acc_t)0;
	}

	// Output layer: logit = B1 + sum_j h[j] * W1[j]
#if VARIANT >= 2
	acc_t q[N_HID];
	OUT_MUL: for (int j = 0; j < N_HID; j++) {
#pragma HLS UNROLL
		q[j] = h[j] * W1[j][0];
	}
	return (acc_t)B1[0] + tree_sum<N_HID, 8>(q);
#else
	acc_t logit = B1[0];
	OUT_MAC: for (int j = 0; j < N_HID; j++) {
#if VARIANT >= 1
#pragma HLS UNROLL
#endif
		logit += h[j] * W1[j][0];
	}
	return logit;
#endif
}
