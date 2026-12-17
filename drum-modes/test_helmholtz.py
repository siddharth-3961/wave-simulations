import numpy as np
from helmholtz import make_mask, build_negative_laplacian, solve_modes
from validate import analytic_rectangle_k2


def test_negative_laplacian_is_symmetric():
    _, _, h, mask = make_mask("l_shape", 15, 15)
    neg_L, _ = build_negative_laplacian(mask, h)
    diff = (neg_L - neg_L.T).nnz
    assert diff == 0


def test_rectangle_fundamental_mode_accuracy():
    _, _, _, eigvals, _ = solve_modes("rectangle", N=40, num_modes=4)
    exact = analytic_rectangle_k2(4)
    rel_err = np.abs(eigvals - exact) / exact
    assert rel_err[0] < 0.005  # < 0.5% error at N=40


def test_eigenvalues_are_positive():
    _, _, _, eigvals, _ = solve_modes("circle", N=30, num_modes=5)
    assert np.all(eigvals > 0)