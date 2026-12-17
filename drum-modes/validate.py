import numpy as np
from scipy.special import jn_zeros
from helmholtz import solve_modes


def analytic_rectangle_k2(num_modes: int, Lx: float = 1.0, Ly: float = 1.0):
    """Exact eigenvalues k² = (mπ/Lx)² + (nπ/Ly)² for m, n >= 1."""
    vals = []
    limit = int(np.ceil(np.sqrt(num_modes))) + 4
    for m in range(1, limit):
        for n in range(1, limit):
            vals.append((m * np.pi / Lx) ** 2 + (n * np.pi / Ly) ** 2)
    return np.sort(vals)[:num_modes]


def analytic_circle_k2(num_modes: int, radius: float = 0.5):
    """Exact eigenvalues k² = (j_{m,n} / R)² from Bessel zeros (m>=1 has multiplicity 2)."""
    vals = []
    for m in range(0, num_modes):
        zeros = jn_zeros(m, num_modes)
        for z in zeros:
            k2 = (z / radius) ** 2
            vals.append(k2)
            if m > 0:
                vals.append(k2)
    return np.sort(vals)[:num_modes]


def run_convergence(shape: str, exact_k2: np.ndarray, grid_sizes=(30, 60, 100, 150)):
    print(f"\n=== Convergence study: {shape} (lowest {len(exact_k2)} modes) ===")
    print(f"{'N':>5} | {'h':>8} | {'Mode 1 Num':>11} | {'Mode 1 Exact':>12} | {'Mode 1 RelErr':>13} | {'Max RelErr (6)':>14}")
    print("-" * 78)
    for N in grid_sizes:
        _, _, _, num_k2, _ = solve_modes(shape, N=N, num_modes=len(exact_k2))
        rel_err = np.abs(num_k2 - exact_k2) / exact_k2
        h = 1.0 / (N + 1)
        print(
            f"{N:5d} | {h:8.5f} | {num_k2[0]:11.4f} | {exact_k2[0]:12.4f} | "
            f"{rel_err[0]:12.4%} | {rel_err.max():13.4%}"
        )


if __name__ == "__main__":
    n_modes = 6
    run_convergence("rectangle", analytic_rectangle_k2(n_modes))
    run_convergence("circle", analytic_circle_k2(n_modes))