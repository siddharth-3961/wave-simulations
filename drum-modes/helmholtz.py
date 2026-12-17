from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import eigsh


def make_mask(shape: str, Nx: int, Ny: int, Lx: float = 1.0, Ly: float = 1.0):
    """Return interior grid coordinates (X, Y), spacing h, and boolean mask.

    All points outside the mask satisfy zero Dirichlet boundary conditions (f = 0).
    """
    h = Lx / (Nx + 1)
    x = np.linspace(h, Lx - h, Nx)
    y = np.linspace(h, Ly - h, Ny)
    X, Y = np.meshgrid(x, y)

    if shape == "rectangle":
        mask = np.ones((Ny, Nx), dtype=bool)
    elif shape == "circle":
        radius = min(Lx, Ly) / 2.0
        cx, cy = Lx / 2.0, Ly / 2.0
        mask = (X - cx) ** 2 + (Y - cy) ** 2 < radius**2
    elif shape == "l_shape":
        mask = ~((X > Lx / 2.0) & (Y > Ly / 2.0))
    else:
        raise ValueError(f"Unknown shape '{shape}'. Choose 'rectangle', 'circle', or 'l_shape'.")

    return X, Y, h, mask


def build_negative_laplacian(mask: np.ndarray, h: float):
    """Build sparse 5-point finite-difference matrix for -∇² with Dirichlet BCs."""
    Ny, Nx = mask.shape
    idx = np.full((Ny, Nx), -1, dtype=int)
    idx[mask] = np.arange(mask.sum())
    M = int(mask.sum())

    rows, cols, vals = [], [], []
    inv_h2 = 1.0 / (h**2)

    interior_r, interior_c = np.where(mask)
    for r, c in zip(interior_r, interior_c):
        p = idx[r, c]
        rows.append(p)
        cols.append(p)
        vals.append(4.0 * inv_h2)

        for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if 0 <= nr < Ny and 0 <= nc < Nx and idx[nr, nc] != -1:
                rows.append(p)
                cols.append(idx[nr, nc])
                vals.append(-inv_h2)

    return coo_matrix((vals, (rows, cols)), shape=(M, M)).tocsr(), idx


def solve_modes(shape: str = "rectangle", N: int = 75, num_modes: int = 16):
    """Solve (-∇²) f = k² f on the given shape with zero Dirichlet boundaries."""
    X, Y, h, mask = make_mask(shape, N, N)
    neg_L, idx = build_negative_laplacian(mask, h)

    # Shift-invert around sigma=0 finds the smallest eigenvalues k² accurately and fast
    eigvals, eigvecs = eigsh(neg_L, k=num_modes, sigma=0.0, which="LM")
    order = np.argsort(eigvals)
    eigvals = eigvals[order]
    eigvecs = eigvecs[:, order]

    return X, Y, mask, eigvals, eigvecs


def plot_modes(shape: str, N: int = 75, num_modes: int = 16, out_dir: Path = Path("docs")):
    X, Y, mask, eigvals, eigvecs = solve_modes(shape, N=N, num_modes=num_modes)

    ncols = 4
    nrows = int(np.ceil(num_modes / ncols))
    fig, axes = plt.subplots(nrows, ncols, figsize=(12, 3 * nrows))
    axes = np.atleast_1d(axes).ravel()

    for i in range(num_modes):
        Z = np.full(mask.shape, np.nan)
        Z[mask] = eigvecs[:, i]
        vmax = np.nanmax(np.abs(Z))

        ax = axes[i]
        ax.contourf(X, Y, Z, levels=40, cmap="RdBu_r", vmin=-vmax, vmax=vmax)
        ax.set_title(f"Mode {i + 1} ($k^2={eigvals[i]:.1f}$)", fontsize=10)
        ax.set_aspect("equal")
        ax.axis("off")

    for ax in axes[num_modes:]:
        ax.axis("off")

    fig.suptitle(f"2D Helmholtz Normal Modes — {shape.replace('_', ' ').title()} (Dirichlet BC, N={N})", fontsize=13)
    plt.tight_layout()

    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"modes_{shape}.png"
    plt.savefig(out_path, dpi=150)
    plt.close(fig)
    print(f"Saved {out_path}")


if __name__ == "__main__":
    docs_dir = Path(__file__).resolve().parent.parent / "docs"
    for shape in ("rectangle", "circle", "l_shape"):
        plot_modes(shape, N=75, num_modes=16, out_dir=docs_dir)