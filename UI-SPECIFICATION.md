# UI Specification

Specification of UI improvements for the application under `/ui`.

---

## Current theme implementation

**Stack:** Next.js 15, **Tailwind CSS v4**, no separate `tailwind.config` file. Tailwind v4 uses `@theme inline` in CSS to expose custom tokens.

**Where theme lives:**

- **`src/app/globals.css`**
  - Defines two CSS variables on `:root`: `--background` and `--foreground` (light by default: `#ffffff` / `#171717`).
  - `@theme inline` maps them to Tailwind as `--color-background` and `--color-foreground` so utilities like `bg-background` / `text-foreground` would be available.
  - `@media (prefers-color-scheme: dark)` overrides the same variables for dark mode (`#0a0a0a` / `#ededed`).
  - `body` uses `background: var(--background)` and `color: var(--foreground)` and sets a generic font (Arial). The root layout also loads Inter from Next.js but does not apply it to the same element consistently.
  - One custom animation (shimmer) with hardcoded amber colors.

**How layout and components actually use it:**

- **Root layout** (`src/app/layout.tsx`) does **not** use the theme variables. The shell uses hardcoded Tailwind classes: `bg-gray-100` for the outer flex container and `bg-gray-50` for the main content area. So the palette in `globals.css` only affects `body` behind that shell; the visible chrome is all raw gray.
- **Sidebar** and **all other components** use **direct Tailwind utility classes** with hardcoded colors: e.g. `bg-gray-800`, `bg-gray-900`, `text-gray-300`, `bg-white`, `border-gray-200`, `text-gray-600`, and semantic colors like `bg-red-50`, `text-red-800`, `border-blue-500`, etc. There is no shared set of design tokens or theme-aware class names; colors are repeated across many files.
- **Shared UI** (e.g. `Button`) uses fixed variant colors (`bg-blue-600`, `bg-gray-200`, `bg-red-600`) rather than theme variables.

**Summary:** Theme is only partially implemented: CSS variables exist and are wired into Tailwind via `@theme inline`, but the layout and components ignore them and use scattered Tailwind grays and semantic colors. Changing the look (e.g. to the logo-based theme) would currently require editing many files.

**Refactoring recommendation:**

- **Centralize the palette** in `globals.css`: define the logo-derived tokens (e.g. `--color-surface-base`, `--color-surface-content`, `--color-sidebar`, `--color-accent`, `--color-accent-secondary`) and expose them via `@theme inline` so Tailwind generates utilities (e.g. `bg-surface-base`, `text-accent`).
- **Use these theme utilities** in the root layout (shell + main) and in the Sidebar first, so one place controls the overall feel. Then migrate high-visibility components (cards, tabs, buttons) to theme-based classes instead of raw `gray-*` / `blue-*` / `red-*` where it makes sense.
- **Keep semantic colors** (e.g. error red, success green) either as separate tokens or as overrides only where meaning is important, so the rest of the UI can switch to the logo palette without hunting through every component.
- **Move reimplemented UI into shared components** so theme and behaviour live in one place:
  - **Status badges:** Introduce a shared **Badge** (or **StatusBadge**) component in `@/components/ui`. Today `getStatusBadgeClass` and the same pill markup (e.g. `inline-flex px-2 py-1 text-xs font-semibold rounded-full`) are duplicated in **TrialsList**, **ExperimentsList**, **AgentSessionsList**, and **MarketDataList**, with minor variants (e.g. MarketDataList also has type and “consistent” badges). The shared component should accept a variant (e.g. `status` with success/running/failed/default, or `type` with new/reused/extended, or `consistent` yes/no/na) and render the right semantic classes so badge styling is consistent and themeable in one file.
  - **Buttons:** Replace raw `<button>` usage with the shared **Button** where possible. Today many secondary/utility actions use custom `<button>` + Tailwind instead of `@/components/ui` Button: refresh and “Clear” in **StrategiesList**, **MarketDataChart**, **MarketDataList**, **ExperimentsList**; “Copy” in **TerminalOutput**; “Back” and tab triggers in **strategy detail**, **trial**, **run**, **agent/run** pages; “View trial”, accept, reject, expand in **TrialsList** and **AgentSessionsList**. Extend the shared Button with variants (e.g. `ghost`, `link`, or `secondary`-only) if needed for back/tabs/icon-only, then migrate these call sites so all interactive buttons go through the shared component and pick up theme (accent, focus ring) from one place.

That way the new theme is **isolated** in CSS and a small set of shared classes; swapping or tuning the palette stays in one place, and the app can stay “not too dark” by driving content background and sidebar from the same token set. Reusing badges and buttons also reduces duplicated logic and makes future theme or behaviour changes easier.

---

## Theme source: brand logo (`resources/logo.svg`)

The following theme elements are derived from the DeepAlphaResearch logo and should anchor the UI palette and feel:

| Role        | Value     | Usage in logo                          |
|------------|-----------|----------------------------------------|
| **Base**   | `#060a12` | Background; very dark blue-black       |
| **Crimson**| `#b11226` | Primary accent; strokes, highlights    |
| **Navy**   | `#123a6f` | Secondary; bars, fills, supporting UI  |
| **Gradient** | `#b11226` → `#123a6f` | Main shape fill; use for hero areas, key CTAs, or brand moments |
| **Texture** | Optional | Subtle scanlines (e.g. white ~3.5% opacity) for panels or backgrounds |

**Style notes from the logo:** Geometric, sharp (square caps, clean paths); minimal decoration; gradient reserved for primary shapes; crimson and navy used sparingly for emphasis.

---

## 1. CLI-like overall theme (logo-anchored, Mistral-inspired)

**Goal:** Shift the overall feel of the app to be more **CLI-like** (terminal-inspired, minimal, developer-friendly), with a **Mistral-inspired** aesthetic—anchored by the **logo palette** above. The overall feel must **not be too dark**: prefer crisp and readable, with sufficient contrast and lighter content areas so the app stays inviting rather than heavy or purely dark-mode.

**Reference:** Mistral's vibe is minimalist, terminal-first, with dark tones and clear typography. Here we align that with the logo: **base `#060a12`**, **accent `#b11226`**, **secondary `#123a6f`**, and the **red-to-navy gradient** for selected hero elements. Keep main content areas **lighter** (e.g. off-white, very light gray, or soft tint) so the overall feel is **not too dark** and the app stays inviting.

**High-level proposed directions (to be detailed later):**

- **Color strategy**
  - **Logo-derived palette:** Use `#060a12` for primary dark surfaces (e.g. sidebar, headers); `#b11226` for primary accents (links, focus, key actions); `#123a6f` for secondary elements (borders, secondary buttons, badges). Reserve the **gradient** (`#b11226` → `#123a6f`) for hero sections, key CTAs, or brand moments.
  - **Not too dark:** Pair any dark base with **lighter main content areas** (e.g. off-white, light gray, or very light warm tone) so the overall feel stays crisp and readable, not heavy or purely dark-mode.
  - Use **muted accents** where needed (e.g. borders, focus states)—aligned with the logo’s restrained use of crimson and navy rather than bright generic UI chrome.
  - **Contrast for visibility:** Ensure sufficient contrast everywhere for accessibility and readability (sidebar, content, and especially **tabs**—see below).
  - **Optional texture:** Subtle scanline-style overlay (e.g. white at low opacity) on panels or backgrounds to echo the logo, used sparingly.

- **Typography**
  - Prefer **clear, readable** fonts for body and headings; consider **monospace** (or monospace accents) for data, code snippets, IDs, and terminal-like elements to reinforce the CLI feel.
  - Keep hierarchy simple and consistent with a minimal, "document-like" or "terminal output" feel.

- **Components and chrome**
  - **Panels, cards, tables:** subtle borders or light background separation (e.g. terminal "frame" feel) rather than heavy shadows or rounded blobs; consider **sharp corners** or modest radius to echo the logo’s geometric style.
  - **Terminal-style tabs:** The UI has several "terminal" or tabbed areas. Provide **sufficient contrast** in order to avoid tabs that blend into the background; keep the overall tab bar readable without making the page feel too dark.
  - **Buttons and controls:** flat or lightly outlined, minimal decoration; use **crimson** (`#b11226`) or **navy** (`#123a6f`) for primary/secondary actions where appropriate; focus on clarity and action.
  - **Sidebar:** use **base** (`#060a12`) and **navy** accents; align typography and density with the new theme. For the **selected page**, show a small **blinking-cursor** animation (terminal-style) next to the active item to reinforce the CLI feel and make the current page obvious at a glance. **Logo** in sidebar stays as-is; theme frames it.
  - **Forms and inputs:** Text inputs, selects, and labels use theme borders and **accent focus ring** (crimson or navy) instead of generic blue; keep red for required/validation where meaningful.
  - **Loading states:** Shared `Loading` component and inline spinners use theme accent (or neutral) for the spinner so they fit the logo palette.
  - **Alerts and banners:** Error (red), success (green), and info (blue) boxes stay **semantic**; keep readable and optionally slightly muted so they don’t overpower the logo palette.
  - **Status badges:** Keep semantic colors (green/yellow/red/gray) for status meaning; optionally use navy for “running” or secondary states where it doesn’t conflict.
  - **Links:** In-content links (e.g. “View trial”) use **primary accent** (crimson); **back navigation** uses secondary (navy or muted).
  - **Charts and tooltips:** Chart containers and tooltips follow panel/card rules; legend and text readable with sufficient contrast; empty states minimal and low-color.
  - **Terminal output:** `TerminalOutput` can use base/navy for frame; keep code/logs/error text semantics.
  - **Shimmer:** The “running” session animation (amber/yellow) can stay semantic or be retuned to theme accent (e.g. navy) for consistency.

- **Layout and density**
  - Slightly **tighter, more structured** layout where it helps (e.g. lists, tables) without cramming—reminiscent of terminal density and alignment.
  - Consistent spacing and alignment; avoid "floating" or overly padded blocks.

- **Icons and imagery**
  - **Keep all current icons**—do not change or replace existing icons; the theme should work with them as-is.
  - For any **new** imagery (e.g. empty states, illustrations), keep it monochrome or low-color and consistent with the CLI style.

**Out of scope for this high-level spec:** Font names, component-by-component specs, or dark/light mode behavior—to be detailed in a later pass. (Hex values are defined above from the logo.)

**Result:** The app feels more CLI-like and Mistral-inspired: minimal, clear, terminal-friendly, with a **logo-anchored palette** (base, crimson, navy, gradient). The overall feel is **not too dark**: main content stays light and readable, tabs have clear contrast for visibility, and existing icons are preserved.

---

## Frontend inventory and coverage

The following list maps actual UI code to the spec so nothing is missed. Items already covered by section 1 are marked ✓; gaps that needed explicit mention are listed and reflected in the bullets above or below.

| Area | What exists in code | Covered in spec? |
|------|---------------------|------------------|
| **Layout** | Root shell (`bg-gray-100` / `bg-gray-50`), Sidebar, main content area | ✓ Color strategy, Sidebar, “not too dark” |
| **Sidebar** | Nav links, logo image, active state (no cursor yet) | ✓ Sidebar + blinking cursor; logo called out below |
| **Buttons** | Shared `Button` (primary/secondary/danger), inline buttons (refresh, copy, back) | ✓ Buttons and controls |
| **Forms** | `Input`, `ArrayInput`, `StrategyParameterInput`, labels, required `*`, `<select>` | ✓ Forms and inputs (see below) |
| **Loading** | Shared `Loading` (spinner + text), inline spinners (e.g. ExperimentForm) | ✓ Loading states (see below) |
| **Panels / cards** | White cards with border, section headings; used in lists, forms, strategy detail, etc. | ✓ Panels, cards, tables |
| **Tables** | StrategiesList, ExperimentsList, TrialsList, RunsList, AgentSessionsList, MarketDataList, StrategyParametersTab | ✓ Panels, cards, tables |
| **Tabs** | Strategy detail (Code / Parameters), Trial (Logs / Metrics / Stack trace), Run (Logs / Metadata / Final strategy) | ✓ Terminal-style tabs |
| **Charts** | `MarketDataChart`, `TimeSeriesChart` (visx), legend, tooltips, empty state | ✓ Charts and tooltips (see below) |
| **Terminal output** | `TerminalOutput` (dark box, code/logs/error variants) | ✓ Terminal-style; can use base/navy for frame |
| **Error / success / info** | Red alert boxes (`bg-red-50`), blue info (`bg-blue-50`), green success text | ✓ Alerts and banners (semantic colors) |
| **Status badges** | Rounded pills (success=green, running=yellow, failed=red, etc.) in lists and tables | ✓ Status badges (semantic) |
| **Links** | Sidebar nav; in-content links (e.g. “View trial”) — currently blue | ✓ Links (primary accent where appropriate) |
| **Focus states** | `focus:ring-2 focus:ring-blue-500` on inputs and selects | ✓ Focus states (accent) |
| **Logo** | Single logo in Sidebar (`/logo.svg`) | ✓ Keep as-is; theme should frame it (sidebar base/navy) |
| **Back navigation** | “Back” link/button on strategy detail, trial, run, agent run pages | ✓ Back navigation (see below) |
| **Empty states** | “No X found”, “No data”, centered text + optional icon | ✓ Icons and imagery (new imagery); panels |
| **Shimmer** | Used on “running” session row in AgentSessionsList (amber/yellow) | ✓ Shimmer (see below) |

**Explicit additions to the spec (so nothing is forgotten):**

- **Forms and inputs:** Text inputs, selects, labels, and required indicators (e.g. red `*`) should use theme borders and **focus ring in accent** (crimson or navy) instead of generic blue; keep semantics (e.g. red for validation) where needed.
- **Loading states:** The shared `Loading` component and any inline spinners should use theme accent (or neutral) for the active part of the spinner so they fit the logo palette.
- **Alerts and banners:** Error (red), success (green), and info (blue) boxes stay **semantic**; ensure they remain readable and, if desired, slightly muted so they don’t overpower the logo palette.
- **Status badges:** Keep semantic colors (green/yellow/red/gray) for status meaning; optionally align “running” or secondary states to navy where it doesn’t conflict.
- **Links:** In-content links (e.g. “View trial”) use **primary accent** (crimson) for consistency with “links, focus, key actions.”
- **Focus states:** Inputs, selects, and buttons use **accent focus ring** (crimson or navy) instead of generic blue.
- **Charts and tooltips:** Chart containers and tooltips follow the same panel/card rules (borders, light background); legend and text remain readable with sufficient contrast; empty states stay minimal and low-color.
- **Back navigation:** Back link/button is treated as a secondary control (e.g. navy or muted) so it doesn’t compete with primary actions.
- **Shimmer:** The “running” session shimmer currently uses amber/yellow. Either keep it as a semantic “in progress” signal or retune to a theme-aligned accent (e.g. navy) so the only custom animation stays consistent with the logo theme.

---

*Further UI improvement items can be added below.*
