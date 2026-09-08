# Cursor Interaction System - Technical Design

## 1. Overview

This feature adds a premium, GPU-friendly cursor layer to the existing Next.js frontend without redesigning the application. The design keeps the current dark futuristic theme, glassmorphism styling, and indigo/violet accents intact while layering subtle cursor-driven visuals only when the device supports fine-pointer interaction and motion is not reduced.

The system must remain client-only, mounted once in the app shell, and must avoid React re-renders on every pointer movement. The design is intentionally conservative: it provides a global spotlight, card-level spotlight/border glow, and a small set of spring-based interactions for key interactive surfaces only.

## 2. Design Goals and Non-Goals

### Goals
- Create a reusable cursor interaction layer with minimal per-page duplication.
- Respect the existing design language in [frontend/app/globals.css](frontend/app/globals.css) and [frontend/app/layout.tsx](frontend/app/layout.tsx).
- Provide smooth cursor-following motion using `requestAnimationFrame`, CSS custom properties, and Framer Motion where appropriate.
- Support hybrid devices correctly: mouse input on touch-capable laptops enables effects; touch-first mobile devices do not.
- Stay accessible under `prefers-reduced-motion: reduce`.
- Avoid layout shifts and unnecessary re-renders.

### Non-Goals
- Redesigning card layouts, navigation, or app theming.
- Implementing a full pointer-tracking library or custom animation framework.
- Applying tilt or magnetic behavior to every element in the app.
- Enabling cursor effects on touch-primary devices.

## 3. Architecture

### 3.1 High-Level Structure

The cursor system is composed of a small shared set of primitives:

- `useCursorPosition`: shared hook that tracks the latest pointer coordinates and input mode without forcing React state updates.
- `CursorGlow`: full-viewport ambient radial glow overlay.
- `CursorSpotlight`: reusable card-level spotlight/border effect.
- `TiltCard`: optional wrapper for selected premium cards.
- `MagneticButton`: wrapper for primary CTA buttons.

### 3.2 Placement in the app

The feature is mounted once in the root app layout, above children but behind application content:

- [frontend/app/layout.tsx](frontend/app/layout.tsx)
- Global cursor layer rendered within the `<body>` as a client component, not as per-page logic.
- Effects are intentionally layered as a passive visual shell so that existing routes continue to function without modifications.

### 3.3 Component boundaries

Recommended structure:

- `frontend/hooks/useCursorPosition.ts`
  - central pointer tracking hook
  - returns the latest pointer values via refs and exposes `enableEffects` / `inputMode`
  - does not trigger render per frame

- `frontend/components/common/CursorEffects.tsx`
  - mounts the global `CursorGlow`
  - optionally mounts the very subtle cursor trail if allowed
  - uses shared cursor data from the hook or a lightweight context-like singleton pattern

- `frontend/components/common/CursorSpotlight.tsx`
  - per-card spotlight + border highlight logic
  - sets CSS custom properties `--mouse-x` and `--mouse-y`
  - can also bind a CSS overlay for the gradient and conic border

- `frontend/components/common/TiltCard.tsx`
  - wrapper for important interactive cards
  - uses Framer Motion `MotionValue` + `useTransform`

- `frontend/components/common/MagneticButton.tsx`
  - wrapper for primary action buttons
  - uses spring animation and `MotionValue`

The design intentionally avoids creating more wrappers than necessary. If a card already uses a common glass-card pattern, the spotlight and tilt are applied through a shared wrapper rather than duplicating logic on each page.

## 4. Hook Architecture

### 4.1 `useCursorPosition`

This hook owns the runtime detection and motion smoothing logic. It does not store mouse coordinates in React state; it keeps them in refs and updates them via a single `requestAnimationFrame` loop.

Responsibilities:
- Handle `pointermove`, `pointerdown`, and `pointerleave` on `window`.
- Track recent coordinates: `x`, `y`.
- Track active input mode: `mouse`, `touch`, `pen`, or `unknown`.
- Decide whether cursor effects are allowed based on:
  - `window.matchMedia('(hover: hover) and (pointer: fine)')`
  - `prefers-reduced-motion`
  - last observed pointer type with hysteresis to avoid flicker
- Expose the values needed by the overlay and wrappers using refs or `MotionValue`s.

Data contract:
- `ref.current.x`, `ref.current.y`
- `ref.current.pointerType`
- `isInteractiveAllowed` (computed, not necessarily React state)
- `isReducedMotion` (from `useReducedMotion()`)

### 4.2 Input detection rules

The requirement is explicit: do not permanently disable effects because `navigator.maxTouchPoints > 0` exists. The algorithm should instead operate on actual pointer activity.

Behavior:
- Desktop mouse: spotlight enabled.
- Touchscreen laptop: touch interaction disables spotlight; mouse/pointer interaction re-enables it.
- Phone/tablet: no spotlight.

Implementation model:
1. Evaluate capability once at mount using `matchMedia('(hover: hover) and (pointer: fine)')`.
2. If the capability is false, never attach listeners for hover cursor effects.
3. If the capability is true, listen for `pointermove`, `pointerdown`, and `pointerleave`.
4. When `event.pointerType === 'mouse'`, set the pointer mode to mouse and keep effects enabled.
5. When `event.pointerType === 'touch'` or `event.pointerType === 'pen'`, do not immediately disable the effect if a recent mouse interaction was seen; instead use a short hysteresis window (for example 120-180 ms) before switching state to non-mouse.
6. This prevents flicker when the user moves between touch and mouse actions on hybrid hardware.

### 4.3 Reduced motion compatibility

The hook should also read Framer Motion’s `useReducedMotion()` and suppress all animations when reduced motion is active.

In reduced motion mode:
- no global glow
- no cursor trail
- no tilt
- no magnetic translation
- no cursor-following animation
- retain base hover/focus states via CSS only

## 5. State and Data Flow

### 5.1 Global overlay flow

1. Root layout mounts `CursorEffects` once.
2. `CursorEffects` calls `useCursorPosition`.
3. The hook updates a shared ref with pointer coordinates and input information.
4. The main animation loop runs once per frame via `requestAnimationFrame`.
5. The glow and trail update in the same frame using CSS custom properties or transformed DOM elements.
6. The application does not re-render on each pointermove.

### 5.2 Card spotlight flow

1. A card wrapper or card component attaches a pointer event listener.
2. On `pointermove`, it calculates local card coordinates: `x = e.clientX - rect.left`, `y = e.clientY - rect.top`.
3. It writes `--mouse-x` and `--mouse-y` onto the element using `element.style.setProperty()`.
4. CSS `radial-gradient` and `conic-gradient` consume those values.
5. On `pointerleave`, it resets the values to the center or a neutral state.

### 5.3 Tilt and magnetic flow

- `TiltCard` uses `MotionValue` for `rotateX`, `rotateY`, and maybe `transformPerspective`.
- `MagneticButton` uses `MotionValue` for `x`, `y` translation.
- These transforms are compositor-friendly and do not require React state on `pointermove`.
- On pointer leave, spring animation returns values to zero / original position.

## 6. CSS Custom Properties and Styling

The design relies on a small number of CSS variables to keep runtime updates cheap and independent from React re-renders.

### 6.1 Global variables

- `--cursor-x`, `--cursor-y`: current viewport cursor position for the ambient glow
- `--mouse-x`, `--mouse-y`: current relative card local cursor position for spotlight and border glow

### 6.2 Global overlay styling

`CursorGlow` is a fixed-position overlay:
- `position: fixed; inset: 0; pointer-events: none; z-index: 0; overflow: hidden`
- `background: radial-gradient(circle at var(--cursor-x, 50vw) var(--cursor-y, 50vh), rgba(99,102,241,0.24), rgba(168,85,247,0.10) 25%, rgba(15,23,42,0) 58%)`
- large soft radius around 600px
- low opacity ≤ 0.15
- `will-change: transform`
- sits behind app content, without changing layout or intercepting interaction

### 6.3 Card spotlight styling

The spotlight is applied to cards using CSS variables in a `@media (hover: hover) and (pointer: fine)` block:

- `background-image: radial-gradient(circle at var(--mouse-x) var(--mouse-y), rgba(99,102,241,0.18), rgba(168,85,247,0.08) 24%, rgba(15,23,42,0) 48%)`
- `::before` or direct background overlay can be used;
- the spotlight never exceeds 0.12 opacity;
- the effect is subtle and does not obscure text or controls.

### 6.4 Border highlight styling

The border highlight uses a conic-gradient centered at `--mouse-x` / `--mouse-y` with a very narrow bright arc and a near-transparent opposite side.

- border opacity remains low, capped around 0.5 on the lit side
- opposite side fades close to transparent
- no animated gradient transition under reduced motion

The same cards that receive the spotlight also receive the cursor-aware border effect: dashboard cards, coding problem cards, resume cards, and mentor suggestion cards.

## 7. Animation Strategy

### 7.1 Global glow animation

- Smooth interpolation via lerp: `current += (target - current) * 0.08 to 0.12`
- Works in a single shared `requestAnimationFrame` callback
- Does not use state updates each frame

### 7.2 Card spotlight animation

- The local card position is updated as a direct style property using `setProperty()`
- No React render on pointer movement
- The spotlight itself is static CSS; only the custom property values move

### 7.3 3D tilt animation

- Use Framer Motion `MotionValue` + `useTransform`
- `rotateX` and `rotateY` clamped to ±2deg
- `spring` config: stiffness ≥ 300, damping ≥ 25
- Only used on important interactive cards, not all elements

### 7.4 Magnetic button animation

- Use Framer Motion `MotionValue` for `x` and `y`
- Maximum offset: 3–5px
- Spring config: stiffness ≥ 400, damping ≥ 20
- `strength` default 0.4; effective translation = `strength * offset`
- Only apply to primary CTA buttons

### 7.5 Cursor trail animation

The trail is optional and deliberately subtle. It is omitted if it would hurt performance or if governing constraints show it is not needed.

Design constraints:
- 3–5 trail particles maximum
- fade from ~0.35 to ~0.05
- size reduction from ~6px to ~2px
- `pointer-events: none`
- disabled on touch devices and reduced motion
- no `setTimeout` per frame; use the shared animation loop

If the performance cost is considered too risky during implementation, the system falls back to the ambient spotlight only and omits the trail.

## 8. Performance Strategy

This system is intentionally designed for high frame rate and low overhead.

- No React state in pointer handlers.
- Only DOM style writing and `MotionValue.set()` updates happen per frame.
- Single `requestAnimationFrame` loop batches global glow + trail + card updates.
- All transform-heavy animations use Framer Motion `MotionValue` and compositor-friendly transforms.
- `will-change: transform` on the glow overlay for rendering hints.
- No layout-affecting styles or DOM insertion per pointer event.
- `useEffect` cleanup removes all animation frames and listeners on unmount.

The design rejects any approach that relies on state updates such as `setMouse` on each move because it would cause tree re-renders and degrade performance.

## 9. Accessibility Strategy

### 9.1 Reduced motion

The app already supports reduced motion and must preserve that behavior. The cursor system follows the same pattern and disables the interactive animation layer when reduced motion is selected.

Under `prefers-reduced-motion: reduce`:
- no global glow
- no trail
- no 3D tilt
- no magnetic movement
- no cursor-following animation
- base hover/focus states remain unchanged

### 9.2 Keyboard accessibility

- Magnetic and tilt effects do not alter focus or keyboard navigation behavior.
- Focus rings, tab ordering, and standard accessibility semantics remain unchanged.
- All CSS hover-driven improvements must be non-blocking and must not replace focus states.

## 10. Touch and Hybrid Device Behavior

### 10.1 Device capability detection

The feature will use `window.matchMedia('(hover: hover) and (pointer: fine)')` as the primary gate.

Rules:
- Mouse-capable devices: full effects enabled
- Touch-primary devices: no spotlight, no trail, no tilt, no magnetic translation
- Hybrid devices: only enable effects when mouse/pointer input is active; touch events do not permanently disable the feature

### 10.2 Hybrid-device flicker prevention

The design avoids flicker by separating “hardware capability” from “active input mode.”

- Capability check decides whether the platform is pointer-capable enough to support the effect.
- Active pointer type decides whether it is currently being used.
- A small hysteresis window prevents rapid toggling between mouse and touch states on hybrid hardware.

This approach satisfies the requirement that `navigator.maxTouchPoints > 0` alone is not enough to disable the feature.

## 11. Integration with the Existing Frontend

### 11.1 Layout integration

The cursor effects are mounted once inside the root app layout:

- [frontend/app/layout.tsx](frontend/app/layout.tsx)
- The overlay is a client component and should render before routes are mounted so that it is available across all pages.
- It remains fixed and non-interactive to prevent any blocker effect.

### 11.2 Existing cards and buttons

The design targets the surfaces already emphasized by the app’s premium style:

- dashboard metric cards
- coding problem cards
- resume upload/result cards
- mentor suggestion cards
- primary CTA buttons such as “Run,” “AI Review,” “Solve,” and “Analyze Resume”

Important: The feature is intentionally selective. It does not attach tilt or magnetic motion to every card or button; it is limited to visually important interactive surfaces.

### 11.3 Existing styling preservation

The design explicitly preserves:
- dark futuristic theme
- glassmorphism surfaces
- indigo/violet accent palette
- existing Framer Motion animation style
- ambient background orbs
- existing reduced-motion support

It does not redesign the application; it only enhances the interaction layer.

## 12. Detailed Implementation Notes for Selected Components

### 12.1 `CursorEffects`

Responsibilities:
- Render the full-screen glow and optional trail overlay
- Use `requestAnimationFrame` to update the glow position and trail particles
- Respect reduced motion and touch-device rules
- `pointer-events: none`
- no layout effect

### 12.2 `CursorSpotlight`

Responsibilities:
- Apply `--mouse-x` and `--mouse-y` to cards
- Provide the background radial glow and border highlight
- Stay within the current glassmorphism system
- Keep CSS logic inside `@media (hover: hover) and (pointer: fine)` to prevent touch usage

### 12.3 `TiltCard`

Responsibilities:
- Add a subtle `rotateX` / `rotateY` transform at hover
- Return to neutral using spring motion
- Skip tilt when reduced motion is enabled or the device is touch-only
- Wrap only important card surfaces

### 12.4 `MagneticButton`

Responsibilities:
- Add a gentle directional pull toward the pointer while hovered
- Limit movement between 3–5px
- Return smoothly via spring
- Skip on touch devices and reduced motion
- Preserve accessibility and focus states

## 13. Testing Strategy

Because this is a design-only phase, the testing plan below is intentionally scoped to implementation validation rather than production code changes.

### 13.1 Component behavior tests
- Verify `CursorEffects` renders only when `matchMedia('(hover: hover) and (pointer: fine)')` is true.
- Verify `CursorEffects` returns `null` under `prefers-reduced-motion: reduce`.
- Verify touch devices never render a trail or spotlight.
- Verify hybrid devices re-enable effects when mouse pointer input is active.
- Verify card spotlight writes `--mouse-x` / `--mouse-y` without state updates.
- Verify `TiltCard` does not rotate on touch devices or reduced motion.
- Verify `MagneticButton` does not translate on touch devices or reduced motion.

### 13.2 Performance smoke tests
- Confirm no React re-renders occur on mousemove during a manual smoke test.
- Confirm there is no layout shift while moving the pointer.
- Confirm the animation loop is single-threaded and cleanup occurs on unmount.

### 13.3 CSS verification
- Confirm the hover glow and border highlight remain subtle and do not cover content.
- Confirm `@media (prefers-reduced-motion: reduce)` disables the non-essential motion layer.
- Confirm the app remains visually consistent with the current dark glassmorphism style.

## 14. Risks and Open Questions

1. Some existing cards may already use custom hover transforms; the implementation must ensure the cursor layer augments, not clashes with, those transforms.
2. The exact list of cards that receive tilt should be confirmed during implementation based on the final mapping of important interactive surfaces.
3. The trail is intentionally optional; if implementation overhead becomes measurable, the design prioritizes the ambient spotlight and disables the trail while preserving the rest of the system.
4. Device detection should remain event-driven rather than static, because some hybrid laptops switch between touch and mouse input in the same session.

## 15. Design Summary

This design creates a small, reusable cursor interaction layer that respects the app’s aesthetic and performance constraints. It is mounted once in the app shell, uses CSS custom properties and `requestAnimationFrame` for smooth movement, limits non-essential motion to specific surfaces, and respects accessibility and hybrid-device input behavior. It delivers a premium effect without introducing layout shifts, blocking pointer interaction, or redesigning the application.
