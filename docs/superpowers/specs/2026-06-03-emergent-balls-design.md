# Emergent Rules Simulator — Design Spec

**Date:** 2026-06-03  
**Status:** Approved  

---

## Product Framing

**User Need:** Experience the moment when a simple mathematical rule produces a surprising, beautiful pattern — and understand *why* it happened.

**Primary Opportunity:** Make the rule legible at the moment of collision — so each deletion feels like a proof, not a coincidence.

**Key Insight:** The divisibility rule is a physical prime sieve. Primes survive not because they are special-cased, but because they mathematically cannot be the larger ball in a factor collision. The simulation does not need to know about primes; primes emerge from the rule.

---

## Design Direction: Contemplative Canvas

Single full-width canvas. Controls in a thin bottom strip. All mathematical events (collision annotations, end-state labels) rendered directly on the canvas — no sidebars, no panels, no modals.

**Visual aesthetic:** Clean/minimal. White/soft-grey canvas (`#f8f8f8`). Crisp numbered circles with subtle drop shadows. Light grey annotation text. Nothing competes with the simulation.

---

## Platform

Single `index.html` file. Vanilla JavaScript. No dependencies, no build step. Opens directly in any browser.

---

## Architecture

Six JS classes inside one `<script>` tag:

| Class | Responsibility |
|---|---|
| `Ball` | position, velocity, radius, number, state (`alive`/`dying`/`dead`) |
| `Annotation` | ephemeral text at collision point — x, y, text, alpha, lifetime |
| `RuleEngine` | ordered array of rule objects; fires on each collision pair |
| `Simulation` | game loop, collision detection, ball lifecycle management |
| `Renderer` | all canvas drawing — balls, annotations, end-state overlay |
| `App` | initialisation, event wiring, control handlers |

---

## Physics

- **Canvas size:** 800×600px, background `#f8f8f8`
- **Ball radius:** 22px — fits 2-digit numbers clearly at all speeds
- **No gravity.** Balls move at constant velocity, direction unchanged except on collisions and wall bounces.
- **Wall bouncing:** reverse the relevant velocity component when a ball edge hits a canvas boundary
- **Elastic circle-circle collisions:** standard 2D elastic collision formula (equal mass). On overlap detected:
  1. Resolve new velocities
  2. Push balls apart to eliminate overlap
  3. Run RuleEngine on the pair
- **Collision detection:** brute-force O(n²) pair check each frame — acceptable for ≤99 balls

---

## Ball Entry

- Balls numbered 2–100 (99 total) spawn sequentially, one every **80ms**
- Each ball spawns at a **random x position** along the top of the canvas
- Initial velocity: **random direction**, uniform speed (modified by speed multiplier)
- No gravity, no downward bias

---

## Rule Engine

Each rule is an object: `{ name, description, enabled, apply(ballA, ballB) }`.

`apply(a, b)` returns `{ annotation: string, deleteBall: Ball }` or `null`.

Rules are checked in order; first match wins per collision pair. Adding future rules = push a new object to the array.

**Rule 1 — Factor Collision:**
```
const [small, large] = a.number < b.number ? [a, b] : [b, a]
if (large.number % small.number === 0):
    return { annotation: `${small.number}|${large.number}`, deleteBall: large }
```

---

## Collision Annotations

When a rule triggers deletion, an `Annotation` is created at the collision midpoint:

- **Text:** e.g. `"2|6"` — monospace font, 13px, colour `#888`
- **Lifetime:** 600ms, alpha fades linearly from 1.0 → 0
- Multiple annotations coexist — expected during the busy early phase

---

## Controls (Bottom Strip)

Always visible. Styled light — secondary to the canvas.

| Element | Behaviour |
|---|---|
| Speed slider | Range 0.25× → 3×, default 1×. Scales velocity multiplier each frame. |
| Restart button | Circular arrow icon. Resets all balls, clears annotations, reruns entry sequence. |
| Rule toggle pills | One pill per rule. Filled = active, outline = inactive. Toggle takes effect on next collision. |

**Manual drop:** Click/tap anywhere on canvas → new ball spawns at click position with random direction velocity. No explicit UI — discoverable through curiosity. Numbers continue sequentially from 101.

---

## End-State Detection

After each deletion, check remaining alive balls: for each alive ball `n`, test whether any other alive ball `m < n` satisfies `n % m === 0`. If no ball fails this test → all survivors are prime → trigger end state.

## End-State Sequence

1. Speed multiplier lerps from current value → 0.3× over 2 seconds (balls slow, do not stop)
2. Semi-transparent white overlay fades in to ~15% opacity (canvas dims)
3. Each surviving ball receives a small `"prime"` label beneath it in light grey
4. Centred text fades in after 1s: *"Only primes remain."*
5. Restart button pulses subtly

**Cancellation:** if user manually drops a composite ball during end state, end state cancels and simulation resumes at normal speed.

---

## File Structure

```
FlightCentre2/
  index.html          ← entire application
  docs/
    superpowers/
      specs/
        2026-06-03-emergent-balls-design.md
```

---

## Out of Scope (v1)

- Event log / collision history panel (Direction B)
- Rule editor / rule cards panel (Direction C)
- Sound
- Mobile touch gestures beyond basic tap-to-drop
- Saving/sharing simulation state
