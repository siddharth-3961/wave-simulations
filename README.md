# Wave Simulations

**[Live Ripple Tank Demo](https://siddharth-3961.github.io/wave-simulations/ripple-tank/)**
<!-- 
![Ripple Tank Demo](docs/ripple_tank.gif) -->

Two finite-difference simulations of the 2D wave equation ($\partial_{tt} u = c^2 \nabla^2 u$), plus a small 1D Fourier synthesis script. The first solves the time-independent Helmholtz eigenvalue problem ($\nabla^2 f = -k^2 f$) for normal modes of 2D membranes (rectangle, circle, and L-shape) with zero Dirichlet boundary conditions. The second is a real-time interactive 2D ripple tank in JavaScript (p5.js) demonstrating superposition, diffraction, and Young's single-, double-, and multi-slit interference.

Both 2D solvers discretize the Laplacian with a 5-point central finite-difference stencil. In `drum-modes/`, the sparse matrix $-\nabla^2$ is solved with `scipy.sparse.linalg.eigsh` using shift-invert (`sigma=0`) to recover the lowest-frequency modes cleanly, and validated against exact analytic eigenvalues (trigonometric for the rectangle, Bessel-function zeros for the circle). In `ripple-tank/`, time is stepped explicitly via leapfrog finite differences; stability requires the 2D Courant–Friedrichs–Lewy (CFL) condition $r = c\Delta t / \Delta x \le 1/\sqrt{2}$ (here $r^2 = 0.1 \le 0.5$).

---

## How to Run

### 1. Drum Modes & Validation (Python)
```bash
pip install -r drum-modes/requirements.txt
python drum-modes/helmholtz.py      # Generates mode plots in docs/
python drum-modes/validate.py       # Prints eigenvalue convergence tables
pytest drum-modes/                  # Runs basic sanity checks
```

### 2. Ripple Tank (Browser)
Open `ripple-tank/index.html` directly in any modern browser, or use the [live GitHub Pages demo](https://siddharth-3961.github.io/wave-simulations/ripple-tank/).

### 3. Fourier Synthesis (Python)
```bash
python fourier-synthesis/main.py    # Generates waveform & spectrogram plots in docs/
```

---

## Validation (Helmholtz Eigenvalues)

Computed eigenvalues $k^2$ compared against exact Dirichlet solutions:
- **Unit square $[0,1]^2$:** $k^2_{m,n} = (m\pi)^2 + (n\pi)^2$ for $m, n \ge 1$.
- **Circle ($R = 0.5$):** $k^2_{m,n} = (j_{m,n} / R)^2$, where $j_{m,n}$ is the $n$-th positive zero of the Bessel function $J_m$ (`scipy.special.jn_zeros`).

| Shape | Grid $N$ | $h = 1/(N+1)$ | Mode 1 Numeric | Mode 1 Exact | Mode 1 Rel. Error | Max Rel. Error (6 modes) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Rectangle | 30 | 0.03226 | 19.7223 | 19.7392 | 0.0856% | 0.6997% |
| Rectangle | 60 | 0.01639 | 19.7348 | 19.7392 | 0.0221% | 0.1811% |
| Rectangle | 100 | 0.00990 | 19.7376 | 19.7392 | 0.0081% | 0.0661% |
| Rectangle | 150 | 0.00662 | 19.7385 | 19.7392 | 0.0036% | 0.0296% |
| Circle | 30 | 0.03226 | 22.4324 | 23.1327 | 3.0275% | 3.7781% |
| Circle | 60 | 0.01639 | 22.6492 | 23.1327 | 2.0903% | 2.3455% |
| Circle | 100 | 0.00990 | 22.8248 | 23.1327 | 1.3312% | 1.4774% |
| Circle | 150 | 0.00662 | 22.9457 | 23.1327 | 0.8085% | 0.8488% |

(On the rectangle, error shrinks at $O(h^2)$; on the circle, Cartesian staircasing of the curved boundary limits convergence to roughly $O(h)$.)

### Normal Mode Gallery

| Rectangular Membrane | Circular Membrane | L-Shaped Membrane |
| :---: | :---: | :---: |
| ![Rectangle Modes](docs/modes_rectangle.png) | ![Circle Modes](docs/modes_circle.png) | ![L-Shape Modes](docs/modes_l_shape.png) |

---

## Ripple Tank Physics

- **Superposition:** Because the wave equation is linear, waves from multiple clicks or slits pass through each other without distortion; amplitudes simply add.
- **Huygens-style diffraction & slits:** When a plane wave hits the barrier, each open slit acts like a secondary source of circular wavelets. Setting **Number of Slits = 1** shows single-slit diffraction (strongest when slit width $\approx \lambda$); **Number of Slits = 2** produces Young's double-slit constructive/destructive interference fringes.

---

## Limitations

- **Reflecting walls (ripple tank):** Outer boundaries are fixed at $u = 0$ (Dirichlet), so waves reflect back into the tank rather than exiting.
- **Cartesian staircasing (drum modes):** Curved boundaries like the circle are approximated on a square grid, reducing accuracy compared to boundary-fitted finite elements.
- **Grid dispersion:** The 5-point Laplacian is slightly anisotropic, so diagonal wavefronts travel at a slightly different speed than axial ones at coarse resolutions.

## Future Work

- Absorbing boundary conditions (e.g., Mur or PML sponge layer) in the ripple tank to eliminate wall reflections.
- Audio synthesis of a struck drum by superposing damped sinusoids at the computed eigenfrequencies $\omega_i \propto \sqrt{k_i^2}$.
- Fringe-spacing measurement overlay in the ripple tank to verify $\lambda = a x / D$.
