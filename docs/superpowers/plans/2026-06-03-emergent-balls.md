# Emergent Rules Simulator Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a single `index.html` browser app where numbered balls (2–100) bounce with elastic physics and disappear when a factor collision rule fires — revealing that only primes survive.

**Architecture:** Single HTML file, vanilla JS, no dependencies or build step. Six classes: `Ball`, `Annotation`, `RuleEngine`, `Simulation`, `Renderer`, `App`. Pure logic functions (`isPrime`, `bounceWalls`, `resolveCollision`) are standalone so they can be tested in `tests.html`. `App` owns the requestAnimationFrame loop; it calls `simulation.update(dt)` then `renderer.draw(simulation)` each frame.

**Tech Stack:** HTML5 Canvas, vanilla JavaScript (ES6 classes), CSS3. No npm, no build step. Open `index.html` directly in browser.

---

## File Map

| File | Purpose |
|---|---|
| `index.html` | Entire application — canvas, CSS, all JS classes |
| `tests.html` | In-browser unit tests for pure logic: `Ball`, `Annotation`, `RuleEngine`, physics functions |

---

## Task 1: Scaffold

**Files:**
- Create: `index.html`
- Create: `tests.html`

- [ ] **Step 1: Create `index.html`**

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Emergent Rules</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      background: #e8e8e8;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      min-height: 100vh;
      font-family: system-ui, -apple-system, sans-serif;
    }
    canvas {
      background: #f8f8f8;
      display: block;
      box-shadow: 0 2px 16px rgba(0,0,0,0.10);
      border-radius: 6px;
    }
    #controls {
      width: 800px;
      display: flex;
      align-items: center;
      gap: 12px;
      padding: 10px 4px;
    }
    #speed-label {
      font-size: 12px;
      color: #999;
      white-space: nowrap;
    }
    #speed {
      flex: 1;
      accent-color: #555;
    }
    #restart {
      background: none;
      border: 1.5px solid #ccc;
      border-radius: 50%;
      width: 32px;
      height: 32px;
      cursor: pointer;
      font-size: 15px;
      display: flex;
      align-items: center;
      justify-content: center;
      color: #666;
      line-height: 1;
      padding: 0;
      transition: border-color 0.15s, color 0.15s;
    }
    #restart:hover { border-color: #888; color: #333; }
    #restart.pulse {
      animation: pulse 1.2s ease-in-out infinite;
    }
    @keyframes pulse {
      0%, 100% { border-color: #ccc; }
      50% { border-color: #555; }
    }
    .rule-pill {
      background: #333;
      color: #fff;
      border: 1.5px solid #333;
      border-radius: 16px;
      padding: 5px 14px;
      cursor: pointer;
      font-size: 12px;
      transition: background 0.15s, color 0.15s;
    }
    .rule-pill.inactive {
      background: transparent;
      color: #aaa;
      border-color: #ccc;
    }
  </style>
</head>
<body>
  <canvas id="canvas" width="800" height="600"></canvas>
  <div id="controls">
    <span id="speed-label">Speed</span>
    <input type="range" id="speed" min="0.25" max="3" step="0.05" value="1">
    <button id="restart" title="Restart">↻</button>
    <div id="rule-toggles"></div>
  </div>
  <script>
    // Classes and functions will be added in subsequent tasks
  </script>
</body>
</html>
```

- [ ] **Step 2: Create `tests.html`**

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Tests</title>
  <style>
    body { font-family: monospace; padding: 20px; background: #fafafa; }
    .pass { color: green; }
    .fail { color: red; font-weight: bold; }
    h2 { margin: 16px 0 8px; font-size: 14px; color: #333; }
  </style>
</head>
<body>
  <h1>Tests</h1>
  <script>
    let passed = 0, failed = 0;
    function assert(condition, label) {
      const el = document.createElement('div');
      if (condition) {
        el.className = 'pass';
        el.textContent = '✓ ' + label;
        passed++;
      } else {
        el.className = 'fail';
        el.textContent = '✗ ' + label;
        failed++;
      }
      document.body.appendChild(el);
    }
    function suite(name) {
      const h = document.createElement('h2');
      h.textContent = name;
      document.body.appendChild(h);
    }
    function assertClose(a, b, label, epsilon = 0.001) {
      assert(Math.abs(a - b) < epsilon, label + ` (got ${a.toFixed(4)}, expected ${b.toFixed(4)})`);
    }

    // ---- classes and tests will be added in subsequent tasks ----

    // Summary (runs last via defer trick — append after all sync code)
    setTimeout(() => {
      const s = document.createElement('p');
      s.style.marginTop = '20px';
      s.style.fontWeight = 'bold';
      s.textContent = `${passed} passed, ${failed} failed`;
      s.style.color = failed > 0 ? 'red' : 'green';
      document.body.appendChild(s);
    }, 0);
  </script>
</body>
</html>
```

- [ ] **Step 3: Open `index.html` in browser**

Verify: grey canvas 800×600 visible, controls strip below it (speed slider, restart button, empty rule area). No JS errors in console.

- [ ] **Step 4: Open `tests.html` in browser**

Verify: shows "0 passed, 0 failed" in green. No errors.

---

## Task 2: Ball + Annotation Classes

**Files:**
- Modify: `index.html` — add `Ball` and `Annotation` classes inside `<script>`
- Modify: `tests.html` — add same classes + tests

- [ ] **Step 1: Add `Ball` and `Annotation` to `tests.html`** (before the summary setTimeout)

```javascript
// ---- Ball ----
class Ball {
  constructor(number, x, y, vx, vy, radius = 22) {
    this.number = number;
    this.x = x;
    this.y = y;
    this.vx = vx;
    this.vy = vy;
    this.radius = radius;
    this.state = 'alive'; // 'alive' | 'dying' | 'dead'
    this.alpha = 1.0;
  }
  isAlive() { return this.state === 'alive'; }
  tick(dt) {
    if (this.state === 'dying') {
      this.alpha -= dt / 300;
      if (this.alpha <= 0) {
        this.alpha = 0;
        this.state = 'dead';
      }
    }
  }
}

// ---- Annotation ----
class Annotation {
  constructor(x, y, text) {
    this.x = x;
    this.y = y;
    this.text = text;
    this.alpha = 1.0;
    this.lifetime = 600;
    this.elapsed = 0;
  }
  tick(dt) {
    this.elapsed += dt;
    this.alpha = Math.max(0, 1 - this.elapsed / this.lifetime);
  }
  isDone() { return this.elapsed >= this.lifetime; }
}

// ---- Tests ----
suite('Ball');
{
  const b = new Ball(6, 100, 200, 10, -10);
  assert(b.number === 6, 'number set');
  assert(b.state === 'alive', 'initial state alive');
  assert(b.isAlive(), 'isAlive() true when alive');
  assert(b.alpha === 1.0, 'initial alpha 1.0');
}
{
  const b = new Ball(7, 0, 0, 0, 0);
  b.state = 'dying';
  b.tick(300);
  assert(b.alpha <= 0, 'alpha reaches 0 after 300ms');
  assert(b.state === 'dead', 'state becomes dead when alpha 0');
}
{
  const b = new Ball(7, 0, 0, 0, 0);
  b.state = 'dying';
  b.tick(150);
  assertClose(b.alpha, 0.5, 'alpha is 0.5 after 150ms');
  assert(b.state === 'dying', 'still dying at 150ms');
}

suite('Annotation');
{
  const a = new Annotation(50, 50, '2|6');
  assert(a.alpha === 1.0, 'initial alpha 1.0');
  assert(!a.isDone(), 'not done at start');
  a.tick(300);
  assertClose(a.alpha, 0.5, 'alpha 0.5 at 300ms');
  assert(!a.isDone(), 'not done at 300ms');
  a.tick(300);
  assert(a.alpha === 0, 'alpha 0 at 600ms');
  assert(a.isDone(), 'done at 600ms');
}
```

- [ ] **Step 2: Open `tests.html`, verify all Ball + Annotation tests pass**

Expected: 14 passed, 0 failed (8 Ball + 6 Annotation).

- [ ] **Step 3: Add `Ball` and `Annotation` to `index.html`** inside `<script>`

Add the same `Ball` and `Annotation` class code (identical to what's in tests.html, excluding the test calls).

- [ ] **Step 4: Commit**

```bash
git add index.html tests.html
git commit -m "feat: add Ball and Annotation classes with tests"
```

---

## Task 3: RuleEngine

**Files:**
- Modify: `index.html` — add `RuleEngine` class
- Modify: `tests.html` — add same class + tests

- [ ] **Step 1: Add `RuleEngine` to `tests.html`** (after Annotation, before suite calls)

```javascript
// ---- RuleEngine ----
class Rule {
  constructor(name, description, enabled, apply) {
    this.name = name;
    this.description = description;
    this.enabled = enabled;
    this.apply = apply;
  }
}

class RuleEngine {
  constructor() {
    this.rules = [
      new Rule(
        'Factor Collision',
        'When two balls collide, if one is a factor of the other, the larger ball is deleted.',
        true,
        (a, b) => {
          const [small, large] = a.number < b.number ? [a, b] : [b, a];
          if (large.number % small.number === 0) {
            return {
              annotation: `${small.number}|${large.number}`,
              deleteBall: large
            };
          }
          return null;
        }
      )
    ];
  }

  apply(a, b) {
    for (const rule of this.rules) {
      if (!rule.enabled) continue;
      const result = rule.apply(a, b);
      if (result) return result;
    }
    return null;
  }
}
```

- [ ] **Step 2: Add RuleEngine tests to `tests.html`**

```javascript
suite('RuleEngine');
{
  const re = new RuleEngine();
  const a = new Ball(2, 0, 0, 0, 0);
  const b = new Ball(6, 0, 0, 0, 0);
  const result = re.apply(a, b);
  assert(result !== null, '2|6: rule triggers');
  assert(result.deleteBall === b, '2|6: larger (6) deleted');
  assert(result.annotation === '2|6', '2|6: annotation text correct');
}
{
  const re = new RuleEngine();
  const a = new Ball(6, 0, 0, 0, 0);
  const b = new Ball(2, 0, 0, 0, 0);
  const result = re.apply(a, b);
  assert(result !== null, '6|2 (reversed order): rule triggers');
  assert(result.deleteBall.number === 6, 'larger (6) still deleted regardless of argument order');
}
{
  const re = new RuleEngine();
  const a = new Ball(7, 0, 0, 0, 0);
  const b = new Ball(3, 0, 0, 0, 0);
  const result = re.apply(a, b);
  assert(result === null, '7 and 3: no factor relation, no deletion');
}
{
  const re = new RuleEngine();
  const a = new Ball(2, 0, 0, 0, 0);
  const b = new Ball(6, 0, 0, 0, 0);
  re.rules[0].enabled = false;
  const result = re.apply(a, b);
  assert(result === null, 'disabled rule returns null');
}
{
  const re = new RuleEngine();
  const a = new Ball(4, 0, 0, 0, 0);
  const b = new Ball(100, 0, 0, 0, 0);
  const result = re.apply(a, b);
  assert(result !== null, '4|100: rule triggers');
  assert(result.deleteBall.number === 100, '100 deleted');
}
```

- [ ] **Step 3: Open `tests.html`, verify all tests pass**

Expected: 23 passed, 0 failed (14 from Task 2 + 9 new).

- [ ] **Step 4: Add `Rule` and `RuleEngine` to `index.html`**

Same code as tests.html (excluding test calls).

- [ ] **Step 5: Commit**

```bash
git add index.html tests.html
git commit -m "feat: add RuleEngine with factor collision rule and tests"
```

---

## Task 4: Physics Functions

**Files:**
- Modify: `index.html` — add `isPrime`, `bounceWalls`, `resolveCollision`
- Modify: `tests.html` — add same functions + tests

- [ ] **Step 1: Add physics functions to `tests.html`**

```javascript
// ---- Physics functions ----
function isPrime(n) {
  if (n < 2) return false;
  for (let i = 2; i <= Math.sqrt(n); i++) {
    if (n % i === 0) return false;
  }
  return true;
}

function bounceWalls(ball, w, h) {
  if (ball.x - ball.radius < 0) {
    ball.x = ball.radius;
    ball.vx = Math.abs(ball.vx);
  } else if (ball.x + ball.radius > w) {
    ball.x = w - ball.radius;
    ball.vx = -Math.abs(ball.vx);
  }
  if (ball.y - ball.radius < 0) {
    ball.y = ball.radius;
    ball.vy = Math.abs(ball.vy);
  } else if (ball.y + ball.radius > h) {
    ball.y = h - ball.radius;
    ball.vy = -Math.abs(ball.vy);
  }
}

function resolveCollision(a, b) {
  const dx = b.x - a.x;
  const dy = b.y - a.y;
  const dist = Math.sqrt(dx * dx + dy * dy);
  if (dist === 0 || dist >= a.radius + b.radius) return false;

  const nx = dx / dist;
  const ny = dy / dist;

  const dvx = a.vx - b.vx;
  const dvy = a.vy - b.vy;
  const impulse = dvx * nx + dvy * ny;

  if (impulse <= 0) return false; // already separating

  a.vx -= impulse * nx;
  a.vy -= impulse * ny;
  b.vx += impulse * nx;
  b.vy += impulse * ny;

  const overlap = (a.radius + b.radius) - dist;
  a.x -= (overlap / 2) * nx;
  a.y -= (overlap / 2) * ny;
  b.x += (overlap / 2) * nx;
  b.y += (overlap / 2) * ny;

  return true;
}
```

- [ ] **Step 2: Add physics tests to `tests.html`**

```javascript
suite('isPrime');
assert(isPrime(2), '2 is prime');
assert(isPrime(3), '3 is prime');
assert(isPrime(7), '7 is prime');
assert(isPrime(97), '97 is prime');
assert(!isPrime(1), '1 is not prime');
assert(!isPrime(4), '4 is not prime');
assert(!isPrime(100), '100 is not prime');
assert(!isPrime(99), '99 is not prime');

suite('bounceWalls');
{
  const b = new Ball(2, 5, 300, -50, 0); // near left wall, moving left
  bounceWalls(b, 800, 600);
  assert(b.vx > 0, 'bounces off left wall: vx now positive');
  assert(b.x === b.radius, 'position corrected to radius from left');
}
{
  const b = new Ball(2, 795, 300, 50, 0); // near right wall, moving right
  bounceWalls(b, 800, 600);
  assert(b.vx < 0, 'bounces off right wall: vx now negative');
  assert(b.x === 800 - b.radius, 'position corrected from right');
}
{
  const b = new Ball(2, 400, 5, 0, -50); // near top wall, moving up
  bounceWalls(b, 800, 600);
  assert(b.vy > 0, 'bounces off top wall: vy now positive');
}
{
  const b = new Ball(2, 400, 595, 0, 50); // near bottom wall, moving down
  bounceWalls(b, 800, 600);
  assert(b.vy < 0, 'bounces off bottom wall: vy now negative');
}

suite('resolveCollision');
{
  // Head-on collision: a moves right, b moves left, directly facing
  const a = new Ball(2, 50, 100, 100, 0);
  const b = new Ball(3, 94, 100, -100, 0); // 44px apart = r+r, overlapping slightly
  const collided = resolveCollision(a, b);
  assert(collided, 'collision detected and resolved');
  assert(a.vx < 0, 'a now moves left after head-on');
  assert(b.vx > 0, 'b now moves right after head-on');
}
{
  // No collision: balls far apart
  const a = new Ball(2, 0, 0, 100, 0);
  const b = new Ball(3, 200, 0, -100, 0);
  const collided = resolveCollision(a, b);
  assert(!collided, 'no collision when far apart');
}
{
  // Already separating: overlapping but moving apart — should not resolve
  const a = new Ball(2, 50, 100, -100, 0); // moving left
  const b = new Ball(3, 94, 100, 100, 0);  // moving right — already separating
  const collided = resolveCollision(a, b);
  assert(!collided, 'no impulse applied when already separating');
}
```

- [ ] **Step 3: Open `tests.html`, verify all tests pass**

Expected: 42 passed, 0 failed (23 from Tasks 2-3 + 8 isPrime + 6 bounceWalls + 5 resolveCollision).

- [ ] **Step 4: Add `isPrime`, `bounceWalls`, `resolveCollision` to `index.html`**

Identical code as tests.html (no test calls).

- [ ] **Step 5: Commit**

```bash
git add index.html tests.html
git commit -m "feat: add physics functions (bounceWalls, resolveCollision, isPrime) with tests"
```

---

## Task 5: Simulation Class

**Files:**
- Modify: `index.html` — add `Simulation` class after physics functions

- [ ] **Step 1: Add `Simulation` class to `index.html`**

```javascript
class Simulation {
  constructor(canvas, ruleEngine) {
    this.canvas = canvas;
    this.ruleEngine = ruleEngine;
    this.balls = [];
    this.annotations = [];
    this.speedMultiplier = 1.0;
    this.nextSpawnIndex = 0;    // 0-based; ball number = index + 2
    this.spawnTimer = 0;
    this.spawnInterval = 80;    // ms between spawns
    this.manualBallNumber = 101;
    this.endState = false;
    this.endStateTimer = 0;
    this.endStateDimAlpha = 0;  // 0 → 0.15
    this.endStateTextAlpha = 0; // 0 → 1
  }

  start() {
    this.reset();
  }

  reset() {
    this.balls = [];
    this.annotations = [];
    this.speedMultiplier = 1.0;
    this.nextSpawnIndex = 0;
    this.spawnTimer = 0;
    this.manualBallNumber = 101;
    this.endState = false;
    this.endStateTimer = 0;
    this.endStateDimAlpha = 0;
    this.endStateTextAlpha = 0;
  }

  update(dt) {
    this._spawnBalls(dt);
    this._moveBalls(dt);
    this._detectCollisions();
    this._tickAnnotations(dt);
    this._tickDyingBalls(dt);
    this._updateEndState(dt);
  }

  _spawnBalls(dt) {
    if (this.nextSpawnIndex >= 99) return; // all 99 balls (2-100) spawned
    this.spawnTimer += dt;
    while (this.spawnTimer >= this.spawnInterval && this.nextSpawnIndex < 99) {
      this._spawnBall(this.nextSpawnIndex + 2);
      this.nextSpawnIndex++;
      this.spawnTimer -= this.spawnInterval;
    }
  }

  _spawnBall(number) {
    const r = 22;
    const x = r + Math.random() * (this.canvas.width - 2 * r);
    const y = r;
    const angle = Math.random() * 2 * Math.PI;
    const speed = 150; // px/s
    this.balls.push(new Ball(number, x, y, Math.cos(angle) * speed, Math.sin(angle) * speed));
  }

  _moveBalls(dt) {
    const effectiveDt = dt * this.speedMultiplier;
    const W = this.canvas.width;
    const H = this.canvas.height;
    for (const ball of this.balls) {
      if (!ball.isAlive()) continue;
      ball.x += ball.vx * effectiveDt / 1000;
      ball.y += ball.vy * effectiveDt / 1000;
      bounceWalls(ball, W, H);
    }
  }

  _detectCollisions() {
    const alive = this.balls.filter(b => b.isAlive());
    for (let i = 0; i < alive.length; i++) {
      for (let j = i + 1; j < alive.length; j++) {
        const a = alive[i];
        const b = alive[j];
        const collided = resolveCollision(a, b);
        if (collided) {
          const result = this.ruleEngine.apply(a, b);
          if (result) {
            result.deleteBall.state = 'dying';
            const mx = (a.x + b.x) / 2;
            const my = (a.y + b.y) / 2;
            this.annotations.push(new Annotation(mx, my, result.annotation));
            this._checkEndState();
          }
        }
      }
    }
  }

  _tickAnnotations(dt) {
    for (const ann of this.annotations) ann.tick(dt);
    this.annotations = this.annotations.filter(a => !a.isDone());
  }

  _tickDyingBalls(dt) {
    for (const ball of this.balls) {
      if (ball.state === 'dying') ball.tick(dt);
    }
  }

  _checkEndState() {
    if (this.endState) return;
    // Wait until all balls have spawned before checking
    if (this.nextSpawnIndex < 99) return;
    const alive = this.balls.filter(b => b.isAlive());
    if (alive.length === 0) return;
    if (alive.every(b => isPrime(b.number))) {
      this.endState = true;
    }
  }

  _updateEndState(dt) {
    if (!this.endState) return;
    this.endStateTimer += dt;
    // Slow down over 2000ms
    if (this.speedMultiplier > 0.3) {
      this.speedMultiplier = Math.max(0.3, this.speedMultiplier - dt / 2000);
    }
    // Dim canvas: fade to 0.15 over 2000ms
    this.endStateDimAlpha = Math.min(0.4, this.endStateTimer / 2000 * 0.4);
    // Text: fade in after 1000ms
    if (this.endStateTimer > 1000) {
      this.endStateTextAlpha = Math.min(1, (this.endStateTimer - 1000) / 800);
    }
  }

  dropBall(x, y) {
    const angle = Math.random() * 2 * Math.PI;
    const speed = 150;
    this.balls.push(new Ball(this.manualBallNumber++, x, y,
      Math.cos(angle) * speed, Math.sin(angle) * speed));
    // Cancel end state if active
    if (this.endState) {
      this.endState = false;
      this.endStateTimer = 0;
      this.endStateDimAlpha = 0;
      this.endStateTextAlpha = 0;
      this.speedMultiplier = 1.0;
    }
  }
}
```

- [ ] **Step 2: Verify no console errors**

Open `index.html`. Console should be clean — `Simulation` class defined but not yet instantiated.

- [ ] **Step 3: Commit**

```bash
git add index.html
git commit -m "feat: add Simulation class with spawn, physics, collision, end-state logic"
```

---

## Task 6: Renderer

**Files:**
- Modify: `index.html` — add `Renderer` class

- [ ] **Step 1: Add `Renderer` class to `index.html`**

```javascript
class Renderer {
  constructor(canvas) {
    this.canvas = canvas;
    this.ctx = canvas.getContext('2d');
  }

  draw(sim) {
    const ctx = this.ctx;
    const W = this.canvas.width;
    const H = this.canvas.height;

    // Clear
    ctx.clearRect(0, 0, W, H);

    // Draw balls (dead ones skipped, dying ones fade)
    for (const ball of sim.balls) {
      if (ball.state === 'dead') continue;
      this._drawBall(ball);
    }

    // Draw annotations
    for (const ann of sim.annotations) {
      this._drawAnnotation(ann);
    }

    // End-state dim overlay
    if (sim.endStateDimAlpha > 0) {
      ctx.fillStyle = `rgba(248,248,248,${sim.endStateDimAlpha})`;
      ctx.fillRect(0, 0, W, H);
    }

    // End-state labels + text
    if (sim.endState) {
      this._drawEndState(sim);
    }
  }

  _drawBall(ball) {
    const ctx = this.ctx;
    const { x, y, radius, number, alpha } = ball;

    ctx.save();
    ctx.globalAlpha = alpha;

    // Shadow
    ctx.shadowColor = 'rgba(0,0,0,0.10)';
    ctx.shadowBlur = 10;
    ctx.shadowOffsetY = 2;

    // Fill
    ctx.beginPath();
    ctx.arc(x, y, radius, 0, Math.PI * 2);
    ctx.fillStyle = '#ffffff';
    ctx.fill();

    // Stroke
    ctx.shadowBlur = 0;
    ctx.shadowOffsetY = 0;
    ctx.strokeStyle = '#cccccc';
    ctx.lineWidth = 1.5;
    ctx.stroke();

    // Number
    ctx.fillStyle = '#444444';
    ctx.font = 'bold 13px system-ui, -apple-system, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(number, x, y);

    ctx.restore();
  }

  _drawAnnotation(ann) {
    const ctx = this.ctx;
    ctx.save();
    ctx.globalAlpha = ann.alpha * 0.7;
    ctx.fillStyle = '#888888';
    ctx.font = '12px "Courier New", monospace';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(ann.text, ann.x, ann.y - 28);
    ctx.restore();
  }

  _drawEndState(sim) {
    const ctx = this.ctx;
    const W = this.canvas.width;
    const H = this.canvas.height;
    const alive = sim.balls.filter(b => b.isAlive());

    // "prime" label under each surviving ball
    if (sim.endStateTextAlpha > 0) {
      ctx.save();
      ctx.globalAlpha = sim.endStateTextAlpha * 0.5;
      ctx.fillStyle = '#aaaaaa';
      ctx.font = '10px system-ui, -apple-system, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'top';
      for (const ball of alive) {
        ctx.fillText('prime', ball.x, ball.y + ball.radius + 4);
      }
      ctx.restore();

      // "Only primes remain." centred bottom
      ctx.save();
      ctx.globalAlpha = sim.endStateTextAlpha;
      ctx.fillStyle = '#888888';
      ctx.font = '14px system-ui, -apple-system, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'bottom';
      ctx.fillText('Only primes remain.', W / 2, H - 16);
      ctx.restore();
    }
  }
}
```

- [ ] **Step 2: Verify no console errors**

Open `index.html`. No errors. Canvas still blank — App not wired yet.

- [ ] **Step 3: Commit**

```bash
git add index.html
git commit -m "feat: add Renderer class"
```

---

## Task 7: App — Wire Everything Together

**Files:**
- Modify: `index.html` — add `App` class + initialization at end of `<script>`

- [ ] **Step 1: Add `App` class and init to `index.html`**

```javascript
class App {
  constructor() {
    this.canvas = document.getElementById('canvas');
    this.ruleEngine = new RuleEngine();
    this.simulation = new Simulation(this.canvas, this.ruleEngine);
    this.renderer = new Renderer(this.canvas);
    this.lastTime = null;

    this._buildRulePills();
    this._bindControls();
  }

  start() {
    this.simulation.start();
    requestAnimationFrame(ts => this._loop(ts));
  }

  _loop(timestamp) {
    const dt = this.lastTime ? Math.min(timestamp - this.lastTime, 50) : 16;
    this.lastTime = timestamp;
    this.simulation.update(dt);
    this.renderer.draw(this.simulation);

    // Pulse restart button during end state
    const restartBtn = document.getElementById('restart');
    if (this.simulation.endState) {
      restartBtn.classList.add('pulse');
    } else {
      restartBtn.classList.remove('pulse');
    }

    requestAnimationFrame(ts => this._loop(ts));
  }

  _buildRulePills() {
    const container = document.getElementById('rule-toggles');
    this.ruleEngine.rules.forEach((rule, i) => {
      const btn = document.createElement('button');
      btn.className = 'rule-pill' + (rule.enabled ? '' : ' inactive');
      btn.textContent = rule.name;
      btn.addEventListener('click', () => {
        rule.enabled = !rule.enabled;
        btn.className = 'rule-pill' + (rule.enabled ? '' : ' inactive');
      });
      container.appendChild(btn);
    });
  }

  _bindControls() {
    document.getElementById('speed').addEventListener('input', e => {
      this.simulation.speedMultiplier = parseFloat(e.target.value);
    });

    document.getElementById('restart').addEventListener('click', () => {
      this.simulation.reset();
      this.simulation.start();
      document.getElementById('speed').value = 1;
      this.simulation.speedMultiplier = 1.0;
    });

    this.canvas.addEventListener('click', e => {
      const rect = this.canvas.getBoundingClientRect();
      const x = e.clientX - rect.left;
      const y = e.clientY - rect.top;
      this.simulation.dropBall(x, y);
    });
  }
}

// Init
const app = new App();
app.start();
```

- [ ] **Step 2: Open `index.html` and verify simulation runs**

Balls should appear one by one from the top, bounce around. Check:
- Balls spawn at rate ~1 per 80ms (all 99 appear within ~8 seconds)
- Balls bounce off walls and each other
- When a factor collision occurs, the larger ball fades out and `"a|b"` annotation appears briefly above the collision point
- "Factor Collision" pill is visible and clickable (toggles grey/inactive)
- Speed slider changes ball speed
- Restart button resets simulation

- [ ] **Step 3: Commit**

```bash
git add index.html
git commit -m "feat: wire App class — simulation running end-to-end"
```

---

## Task 8: End-State Verification + Polish

**Files:**
- Modify: `index.html` — visual tuning

- [ ] **Step 1: Run simulation to completion**

Let the simulation run without touching anything. After most balls have been deleted:
- Canvas should dim slightly
- Surviving balls should have "prime" labels beneath them
- "Only primes remain." should appear at the bottom
- Restart button should pulse
- All surviving ball numbers should be prime (2, 3, 5, 7, 11, 13, ...)

If any non-prime survives, check `_checkEndState()` logic and the RuleEngine.

- [ ] **Step 2: Verify rule toggle cancels deletions**

During a run, click "Factor Collision" pill to disable it. Balls should continue bouncing but no more disappear. Click it again to re-enable — deletions resume on next eligible collision.

- [ ] **Step 3: Verify manual drop**

During a run (or after end state), click the canvas. A new numbered ball (101, 102...) should appear at click position moving in a random direction. If during end state, the dim overlay and text should disappear and speed return to 1×.

- [ ] **Step 4: Verify restart**

Click restart. All balls clear, speed resets to 1×, new entry sequence begins cleanly.

- [ ] **Step 5: Commit**

```bash
git add index.html
git commit -m "feat: emergent balls simulator complete"
```

---

## Self-Review Checklist (for implementer)

After completing all tasks, verify:

- [ ] All 99 balls (2–100) spawn correctly
- [ ] Only prime-numbered balls survive a full run
- [ ] `"a|b"` annotation appears at collision midpoint and fades in 600ms
- [ ] End-state dim + "prime" labels + "Only primes remain." appear
- [ ] Speed slider range 0.25×–3× works correctly
- [ ] Restart clears everything and restarts spawn sequence
- [ ] Rule toggle disables/enables deletions in real time
- [ ] Canvas click drops a new ball at click position
- [ ] Manual drop during end state cancels end state
- [ ] No console errors throughout
- [ ] `tests.html` shows 42 passed, 0 failed
