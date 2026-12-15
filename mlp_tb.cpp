// Self-checking testbench: compares mlp() with the Python reference (task1.py exports).
// Reads test_x.txt, test_y.txt, py_logit.txt, bound_x.txt, bound_logit.txt from the current folder.
// PASS needs: every logit within TOL of Python, every class equal to Python's, accuracy >= MIN_ACC.
// Returns 0 on PASS (Vitis HLS treats a non-zero return as a failed simulation).
#include <stdio.h>
#include <math.h>
#include "mlp.h"

#define MAX_N   200
#ifdef FIXED
#define TOL     0.05    // fixed point: under half the smallest test |logit| (0.11), so no class can flip
#else
#define TOL     1e-4    // max |C++ logit - Python logit| (float32 vs Python's float64)
#endif
#define MIN_ACC 0.97    // quality threshold on the held-out test set

static int read_rows(const char *name, float x[][N_IN], int max)
{
	FILE *f = fopen(name, "r");
	if (!f) { printf("cannot open %s\n", name); return -1; }
	int n = 0;
	for (; n < max; n++) {
		int k = 0;
		while (k < N_IN && fscanf(f, "%f", &x[n][k]) == 1) k++;
		if (k < N_IN) break;
	}
	fclose(f);
	return n;
}

static int read_col(const char *name, float v[], int max)
{
	FILE *f = fopen(name, "r");
	if (!f) { printf("cannot open %s\n", name); return -1; }
	int n = 0;
	while (n < max && fscanf(f, "%f", &v[n]) == 1) n++;
	fclose(f);
	return n;
}

// Runs mlp() on n inputs; returns the number that fail the tolerance or class check.
static int check(const char *label, float x[][N_IN], const float ref[], int n,
                 float out[], double *max_err)
{
	int fails = 0;
	*max_err = 0;
	for (int s = 0; s < n; s++) {
		in_t in[N_IN];
		for (int k = 0; k < N_IN; k++) in[k] = x[s][k];   // host-side quantisation for fixed point
		acc_t r = mlp(in);
		out[s] = (float)r;
		double e = fabs(out[s] - ref[s]);
		if (e > *max_err) *max_err = e;
		if (e > TOL || (out[s] > 0) != (ref[s] > 0)) {
			fails++;
			printf("  %s %d: C++ %.6f  Python %.6f  err %.2e  FAIL\n", label, s, out[s], ref[s], e);
		}
	}
	return fails;
}

int main()
{
	static float x[MAX_N][N_IN], bx[MAX_N][N_IN];
	static float y[MAX_N], ref[MAX_N], bref[MAX_N], out[MAX_N], bout[MAX_N];

	int n  = read_rows("test_x.txt", x, MAX_N);
	int ny = read_col("test_y.txt", y, MAX_N);
	int nr = read_col("py_logit.txt", ref, MAX_N);
	int nb = read_rows("bound_x.txt", bx, MAX_N);
	int nbr = read_col("bound_logit.txt", bref, MAX_N);
	if (n <= 0 || ny != n || nr != n || nb <= 0 || nbr != nb) {
		printf("input files missing or inconsistent (%d %d %d %d %d)\n", n, ny, nr, nb, nbr);
		return 1;
	}

	double err_t, err_b;
	int fail_t = check("test", x, ref, n, out, &err_t);
	int fail_b = check("boundary", bx, bref, nb, bout, &err_b);

	// Predictive quality against the true labels (1 = malignant)
	int tp = 0, tn = 0, fp = 0, fn = 0;
	for (int s = 0; s < n; s++) {
		int p = out[s] > 0, t = y[s] > 0.5f;
		tp += p && t; tn += !p && !t; fp += p && !t; fn += !p && t;
	}
	double acc = (double)(tp + tn) / n;
	double f1 = 2.0 * tp / (2.0 * tp + fp + fn);

	FILE *fo = fopen("cpp_logit.txt", "w");
	if (fo) { for (int s = 0; s < n; s++) fprintf(fo, "%.9g\n", out[s]); fclose(fo); }

	printf("Test set:  %d/%d match Python (tol %.0e), max |err| %.3e\n", n - fail_t, n, TOL, err_t);
	printf("Boundary:  %d/%d match Python, max |err| %.3e\n", nb - fail_b, nb, err_b);
	printf("Quality:   accuracy %.4f (%d/%d), F1 %.4f, TN %d FP %d FN %d TP %d (threshold %.2f)\n",
	       acc, tp + tn, n, f1, tn, fp, fn, tp, MIN_ACC);

	int pass = fail_t == 0 && fail_b == 0 && acc >= MIN_ACC;
	printf(pass ? "*** PASS ***\n" : "*** FAIL ***\n");
	return pass ? 0 : 1;
}
