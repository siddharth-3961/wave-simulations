let gridSize = 80;       // spatial resolution (gridSize x gridSize)
let grid, prevGrid, mask;
let damping = 0.999;     // slight attenuation per substep
let c = 1.0;             // wave speed (dt/dx factor absorbed into r2 = 0.1 <= 0.5 CFL limit)
let r2 = 0.1;            // Courant number squared: c^2 * (dt/dx)^2
let cellSize;
let substeps = 4;        // substeps per animation frame

// Slit parameters
let slitWidth = 5;
let slitSeparation = 10;
let numSlits = 2;
let obstaclePosition = 20;

// Simulation state
let paused = false;
let continuousWave = false;
let wavePhase = 0;

function setup() {
  let canvas = createCanvas(400, 400);
  canvas.parent("canvas-holder");
  cellSize = width / gridSize;

  initGrids();
  bindControls();
  createObstacles();
}

function initGrids() {
  grid = Array.from({ length: gridSize }, () => new Array(gridSize).fill(0));
  prevGrid = Array.from({ length: gridSize }, () => new Array(gridSize).fill(0));
  mask = Array.from({ length: gridSize }, () => new Array(gridSize).fill(0));
}

function bindControls() {
  const sepEl = document.getElementById("slitSep");
  const widthEl = document.getElementById("slitWidth");
  const numEl = document.getElementById("numSlits");

  sepEl.addEventListener("input", () => {
    slitSeparation = int(sepEl.value);
    document.getElementById("slitSepVal").textContent = slitSeparation;
    createObstacles();
  });

  widthEl.addEventListener("input", () => {
    slitWidth = int(widthEl.value);
    document.getElementById("slitWidthVal").textContent = slitWidth;
    createObstacles();
  });

  numEl.addEventListener("input", () => {
    numSlits = int(numEl.value);
    document.getElementById("numSlitsVal").textContent = numSlits;
    createObstacles();
  });

  const contBtn = document.getElementById("continuousBtn");
  contBtn.addEventListener("click", () => {
    continuousWave = !continuousWave;
    contBtn.classList.toggle("active", continuousWave);
  });

  document.getElementById("pulseBtn").addEventListener("click", emitPlanePulse);

  const pauseBtn = document.getElementById("pauseBtn");
  pauseBtn.addEventListener("click", () => {
    paused = !paused;
    pauseBtn.textContent = paused ? "Play" : "Pause";
  });

  document.getElementById("clearBtn").addEventListener("click", () => {
    for (let i = 0; i < gridSize; i++) {
      for (let j = 0; j < gridSize; j++) {
        grid[i][j] = 0;
        prevGrid[i][j] = 0;
      }
    }
  });
}

function draw() {
  background(0);

  if (!paused) {
    for (let s = 0; s < substeps; s++) {
      if (continuousWave) {
        wavePhase += 0.15;
        let sourceVal = Math.sin(wavePhase) * 6;
        for (let j = 1; j < gridSize - 1; j++) {
          prevGrid[1][j] = sourceVal;
        }
      }

      for (let i = 1; i < gridSize - 1; i++) {
        for (let j = 1; j < gridSize - 1; j++) {
          if (mask[i][j] === 1) {
            grid[i][j] = 0;
            continue;
          }

          let laplacian =
            prevGrid[i + 1][j] +
            prevGrid[i - 1][j] +
            prevGrid[i][j + 1] +
            prevGrid[i][j - 1] -
            4 * prevGrid[i][j];

          grid[i][j] = (2 * prevGrid[i][j] - grid[i][j] + c * c * r2 * laplacian) * damping;
        }
      }

      // Swap buffers inside the substep loop so each substep advances time
      let temp = prevGrid;
      prevGrid = grid;
      grid = temp;
    }
  }

  // Render field
  noStroke();
  for (let i = 1; i < gridSize - 1; i++) {
    for (let j = 1; j < gridSize - 1; j++) {
      if (mask[i][j] === 1) {
        fill(200, 80, 60); // barrier
      } else {
        let colorValue = map(prevGrid[i][j], -5, 5, 0, 255);
        fill(colorValue);
      }
      rect(i * cellSize, j * cellSize, cellSize, cellSize);
    }
  }
}

// Mouse click: symmetric 7x7 Gaussian disturbance
function mousePressed() {
  if (mouseX < 0 || mouseX >= width || mouseY < 0 || mouseY >= height) return;

  let x = floor(mouseX / cellSize);
  let y = floor(mouseY / cellSize);
  let sigma = 1.5;

  for (let dx = -3; dx <= 3; dx++) {
    for (let dy = -3; dy <= 3; dy++) {
      let nx = x + dx;
      let ny = y + dy;
      if (nx > 1 && nx < gridSize - 1 && ny > 1 && ny < gridSize - 1 && mask[nx][ny] === 0) {
        let distSq = dx * dx + dy * dy;
        prevGrid[nx][ny] += exp(-distSq / (2 * sigma * sigma)) * 8;
      }
    }
  }
}

function emitPlanePulse() {
  for (let j = 1; j < gridSize - 1; j++) {
    prevGrid[1][j] = 12;
  }
}

function createObstacles() {
  let mid = gridSize / 2;
  for (let i = 0; i < gridSize; i++) {
    for (let j = 0; j < gridSize; j++) {
      mask[i][j] = 0;
    }
  }

  for (let j = 0; j < gridSize; j++) {
    mask[obstaclePosition][j] = 1;
  }

  let start = mid - ((numSlits - 1) * slitSeparation) / 2;
  for (let s = 0; s < numSlits; s++) {
    let slitStart = floor(start + s * slitSeparation - slitWidth / 2);
    let slitEnd = slitStart + slitWidth;
    for (let j = max(0, slitStart); j < min(gridSize, slitEnd); j++) {
      mask[obstaclePosition][j] = 0;
    }
  }

  // Zero out any wave amplitude trapped inside the updated barrier
  for (let j = 0; j < gridSize; j++) {
    if (mask[obstaclePosition][j] === 1) {
      grid[obstaclePosition][j] = 0;
      prevGrid[obstaclePosition][j] = 0;
    }
  }
}