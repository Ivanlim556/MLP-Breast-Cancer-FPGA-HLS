// Host (laptop CPU) speed of the C++ inference kernel, for the CPU vs FPGA comparison.
// Build: g++ -O2 mlp.cpp mlp_bench.cpp -o mlp_bench.exe   (mlp() lives in a separate file,
// so every sample is a real function call; no file I/O inside the timed loop)
#include <stdio.h>
#include <chrono>
#include "mlp.h"

#define MAX_N 200

int main()
{
	static in_t x[MAX_N][N_IN];   // float build only (the CPU baseline)
	int n = 0;
	FILE *f = fopen("test_x.txt", "r");
	if (!f) { printf("cannot open test_x.txt\n"); return 1; }
	for (; n < MAX_N; n++) {
		int k = 0;
		while (k < N_IN && fscanf(f, "%f", &x[n][k]) == 1) k++;
		if (k < N_IN) break;
	}
	fclose(f);

	const int reps = 20000;
	double best = 1e9, sum = 0;
	for (int trial = 0; trial < 5; trial++) {
		auto t0 = std::chrono::steady_clock::now();
		for (int r = 0; r < reps; r++)
			for (int s = 0; s < n; s++)
				sum += mlp(x[s]);  // keeps the calls from being optimised away
		double t = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
		if (t < best) best = t;
	}
	double total = (double)reps * n;
	printf("samples=%d reps=%d  C++ mlp(): %.1f ns/inference, %.2f M inferences/s  (checksum %.3f)\n",
	       n, reps, best / total * 1e9, total / best / 1e6, sum);
	return 0;
}
