# UI Implementation Prompt

Use this document as a **concrete, sequential implementation prompt** for a coding assistant. It implements the UI described in **`UI-SPECIFICATION.md`** (CLI-like, logo-anchored theme; “not too dark”; shared Badge and Button usage; theme tokens everywhere). All work is under **`/ui`** (Next.js 15, Tailwind CSS v4).

**Conventions used below:**

- **Follow current codebase:** Keep existing patterns (file layout, Tailwind v4, `@theme inline`, component locations, semantic colors for status/error/success, existing icons).
- **Refactor / change:** Explicitly stated; e.g. centralize palette, introduce shared Badge, extend Button, replace raw `gray-*`/`blue-*` in layout and components with theme utilities.

---

## Phase 1: Theme foundation (CSS and layout)

### Step 1.1 — Centralize logo-derived palette in `ui/src/app/globals.css`

**Refactor.** Replace the current `:root` variables and `@theme inline` with a **logo-anchored palette** and expose it to Tailwind.

- **Remove** the existing `--background` / `--foreground` and the `@media (prefers-color-scheme: dark)` block (we are defining a single, explicit theme).
- **Define** on `:root`:
  - **Base (dark):** `--color-base: #060a12` — primary dark surfaces (sidebar, headers).
  - **Surface (content):** `--color-surface: #f8f9fa` (or similar very light gray) — main content area; keeps the app “not too dark”.
  - **Surface border:** `--color-surface-border: #e5e7eb` — borders for panels/cards.
  - **Accent (crimson):** `--color-accent: #b11226` — primary accent (links, focus, key actions).
  - **Secondary (navy):** `--color-secondary: #123a6f` — secondary elements (borders, secondary buttons, badges).
  - **Text primary:** `--color-text: #171717`.
  - **Text muted:** `--color-text-muted: #6b7280`.
- In **`@theme inline`**, map these so Tailwind generates utilities, e.g. `--color-base`, `--color-surface`, `--color-accent`, `--color-secondary`, etc. (Follow the existing pattern of mapping `--color-background` / `--color-foreground`; add the new tokens.)
- **Body:** Set `background: var(--color-surface)` and `color: var(--color-text)`; keep or align font with the root layout (see Step 1.2).
- **Shimmer:** Either keep the current amber/yellow shimmer keyframes and `.shimmer` class as-is (semantic “in progress”) or **retune** the gradient to use theme accent (e.g. `#123a6f` for a navy shimmer). Document the choice in a short comment in CSS.

**Follow current:** Tailwind v4, no separate `tailwind.config`; all theme in `globals.css` via `@theme inline`.

### Step 1.2 — Root layout: use theme utilities

**Refactor.** In `ui/src/app/layout.tsx`, stop using hardcoded grays for the shell.

- Replace the outer flex container class (e.g. `bg-gray-100`) with **`bg-surface`** (or the equivalent theme utility you exposed for `--color-surface`).
- Replace the main content area (e.g. `bg-gray-50`) with the same **surface** token so the content area is explicitly theme-driven.
- **Follow current:** Keep `Inter` (or existing font) applied to `body`; ensure one consistent font for the root so typography is predictable. No new fonts required unless you add a monospace for code/IDs later (spec allows “consider monospace” for data/code).

### Step 1.3 — Sidebar: theme colors + blinking cursor for active item

**Refactor.** In `ui/src/components/layout/Sidebar.tsx`:

- Replace the sidebar container background (e.g. `bg-gray-800`) with **`bg-base`** (theme token for `#060a12`).
- Nav link styles:
  - **Active:** Use theme secondary (navy) for background and white/light text, e.g. `bg-secondary` (or a dedicated `--color-sidebar-active` if you prefer) and ensure contrast. **Add a small blinking-cursor animation** next to the active item (e.g. a thin `|` or block that animates opacity) to reinforce CLI feel and make the current page obvious.
  - **Inactive:** Use muted text and hover state (e.g. theme-based muted + hover background), no raw `gray-300` / `gray-700`.
- **Follow current:** Keep logo `src`, alt, and position as-is; keep nav structure and `lucide-react` icons; do not replace icons.

**New asset:** Implement the blinking cursor with CSS (e.g. `@keyframes blink` in `globals.css` and a small element or pseudo-element in the active nav item). No new image assets.

---

## Phase 2: Shared UI components (Badge, Button, Input, Loading)

### Step 2.1 — Add shared Badge component

**Refactor (new component).** Create `ui/src/components/ui/Badge.tsx` and export it from `ui/src/components/ui/index.ts`.

- **Purpose:** Single place for all status/type/consistent pill badges so styling is consistent and themeable; replaces duplicated `getStatusBadgeClass` + repeated `inline-flex px-2 py-1 text-xs font-semibold rounded-full` across TrialsList, ExperimentsList, AgentSessionsList, MarketDataList.
- **API (minimal):**
  - `variant`: `'status'` | `'type'` | `'consistent'`.
  - For `variant="status"`: `status: string` (e.g. `'success' | 'running' | 'failed' | 'downloading'` or generic string; normalize with `.toLowerCase()`). Map to **semantic** classes: success → green, running → yellow, failed → red, default → gray. **Optional:** allow “running” to use navy for background/text if it fits the spec (otherwise keep yellow).
  - For `variant="type"`: `type: string` (e.g. `'new' | 'reused' | 'extended'`). Map to current MarketDataList semantics: new → blue, reused → yellow, extended → indigo, default → gray.
  - For `variant="consistent"`: `value: boolean | null`. Map to green (true), red (false), gray (null).
  - **Shimmer:** Optional prop `shimmer?: boolean` for “running” status (e.g. AgentSessionsList). When true, apply the existing `.shimmer` class in addition to the status background so the running state stays visible.
- **Styling:** Use the same pill style as today: `inline-flex px-2 py-1 text-xs font-semibold rounded-full` plus variant-driven background/text classes. Keep **semantic** colors (green/yellow/red/blue/indigo/gray) for meaning; do not force logo crimson/navy on status badges except optionally for “running” as above.
- **Follow current:** Same visual outcome as current badges; same semantic mapping as in TrialsList, ExperimentsList, AgentSessionsList, MarketDataList. No new dependencies.

### Step 2.2 — Replace local badge logic with Badge component

**Refactor.** In each of the following, remove the local `getStatusBadgeClass` (and `getTypeBadgeClass` / `getConsistentBadgeClass` where present) and the inline `<span className={...}>` badge markup; render `<Badge variant="..." status={...} />` (or `type` / `value` for type/consistent) instead.

- **TrialsList** (`ui/src/components/dashboard/TrialsList.tsx`): Status badge in table; remove `getStatusBadgeClass` and prop drilling if it was passed to a child (replace with direct Badge usage).
- **ExperimentsList** (`ui/src/components/dashboard/ExperimentsList.tsx`): Status badge in table.
- **AgentSessionsList** (`ui/src/components/agent/AgentSessionsList.tsx`): Status badge with optional shimmer for “running”; use Badge with `shimmer={true}` when status is running.
- **MarketDataList** (`ui/src/components/market_data/MarketDataList.tsx`): Status, type, and consistent badges; use Badge with `variant="status"`, `variant="type"`, and `variant="consistent"` respectively.
- **Agent run page** (`ui/src/app/agent/run/page.tsx`): Replace the inline pill (e.g. `bg-white/60`) with Badge if it represents a status/type; otherwise keep a minimal pill with theme or semantic class.

Update any shared types or props that exposed `getStatusBadgeClass` (e.g. in TrialsList props) so callers no longer pass a function; they just render Badge where needed.

### Step 2.3 — Extend shared Button and use theme

**Refactor.** In `ui/src/components/ui/Button.tsx`:

- **Primary:** Use theme accent (crimson) for background, hover, and focus ring: e.g. `bg-accent` / `hover:bg-accent` (with a slightly darker shade if needed) and `focus:ring-accent`.
- **Secondary:** Use theme secondary (navy) or a light surface border for background; keep focus ring accent.
- **Danger:** Keep red for destructive actions; optionally use a theme-aligned red or keep `bg-red-600` etc. for clarity.
- Add a **ghost/link-style** variant if needed for back buttons and tab-like triggers: minimal background, theme secondary or muted text, accent on hover/focus. Name it e.g. `ghost` or `link` and use it where the spec says “back navigation” or “tab triggers.”
- **Follow current:** Same props API (`children`, `onClick`, `type`, `variant`, `disabled`, `className`); same base structure (`px-4 py-2 rounded font-medium transition-colors focus:outline-none focus:ring-2 focus:ring-offset-2`). Only the color classes switch to theme tokens and new variant.

### Step 2.4 — Migrate raw buttons to shared Button

**Refactor.** Replace raw `<button>` elements with `<Button>` where the action is a primary, secondary, or utility control (refresh, clear, copy, back, tab trigger). Prefer the new ghost/link variant for back and tab triggers.

- **StrategiesList:** Refresh button → `Button` with appropriate variant (e.g. ghost or secondary).
- **MarketDataChart:** “Clear all” → `Button` (e.g. secondary).
- **MarketDataList:** Refresh (and any clear/filter) → `Button`.
- **ExperimentsList:** Refresh, Clear (filter) → `Button`.
- **TerminalOutput:** Copy → `Button` (e.g. ghost or secondary, small).
- **Strategy detail page** (`ui/src/app/strategy/[strategy_name]/[strategy_version]/page.tsx`): Back button and tab triggers → `Button` with ghost/link variant.
- **Trial page** (`ui/src/app/dashboard/trial/[trial_id]/page.tsx`): Back and tab triggers → `Button`.
- **Agent run page** (`ui/src/app/agent/run/page.tsx`): Back → `Button` (ghost/link).
- **Agent run by session/number** (`ui/src/app/agent/run/[session_id]/[run_number]/page.tsx`): Back and tab triggers → `Button`.
- **TrialsList / AgentSessionsList:** “View trial”, “Accept”, “Reject”, expand/collapse controls → use `Button` where it’s a clear CTA (e.g. “View trial” as primary or secondary; icon-only or text buttons as ghost/secondary as appropriate).

**Follow current:** Behaviour and placement unchanged; only the element and styling come from the shared component so focus and theme are consistent.

### Step 2.5 — Input and Loading: theme focus and spinner

**Refactor.**

- **Input** (`ui/src/components/ui/Input.tsx`): Replace `border-gray-300`, `focus:ring-blue-500`, `focus:border-blue-500` with theme tokens: border use `border-surface-border` (or equivalent), focus ring and focus border use **accent** (crimson). Label/text can use `text-text` and `text-text-muted`; keep red for required `*`.
- **Loading** (`ui/src/components/ui/Loading.tsx`): Replace spinner color (e.g. `border-t-blue-600`) with theme **accent** (or secondary); keep border base as a neutral. Text use theme muted.

**Follow current:** Same props and structure; only color classes updated to theme.

---

## Phase 3: High-visibility areas (cards, tables, tabs, TerminalOutput, charts)

### Step 3.1 — Panels, cards, tables: theme borders and backgrounds

**Refactor.** Use theme surface and border tokens for panels/cards and table chrome so the UI is not raw gray.

- **Layout pattern:** Card/panel outer: `bg-white` or a dedicated “card” token (e.g. same as surface or a slight step). Border: `border-surface-border`. Headers and dividers: `border-surface-border`. Table headers: light background (e.g. surface or a subtle gray from theme) and theme text muted.
- Apply in:
  - **StrategiesList, ExperimentsList, TrialsList, RunsList, AgentSessionsList, MarketDataList, MarketDataChart:** Card wrapper, header row, table `thead`/`tbody` dividers, and section headings.
  - **Strategy detail page:** Main content card and parameter/code sections.
  - **Dashboard, experiment, agent, market_data pages:** Any white/gray cards and borders.
- **Follow current:** Structure (sections, tables, headers) unchanged; only replace `bg-gray-50`, `border-gray-200`, `text-gray-500`, etc. with theme utilities. Prefer **sharp corners or modest radius** per spec (e.g. `rounded-md` or `rounded-lg`); avoid heavy shadows.

### Step 3.2 — Terminal-style tabs: contrast and theme

**Refactor.** Tabs must have **sufficient contrast** so they don’t blend into the background; keep the page “not too dark.”

- **Locations:** Strategy detail (Code / Parameters), Trial (Logs / Metrics / Stack trace), Run (Logs / Metadata / Final strategy), Agent run by session/number.
- **Styling:** Use theme border for the tab bar (e.g. `border-b border-surface-border`). **Active tab:** Accent (crimson) or secondary (navy) for bottom border and text (e.g. `border-b-2 border-accent text-accent` or navy equivalent). **Inactive:** Muted text, no heavy background. Ensure contrast meets readability.
- Replace current `border-blue-500 text-blue-600` (and gray variants) with theme tokens. If tabs are implemented as buttons, use the shared Button ghost/link variant for consistency.

### Step 3.3 — TerminalOutput and charts

**Refactor.**

- **TerminalOutput** (`ui/src/components/shared/TerminalOutput.tsx`): Frame background and border use **base** and **secondary** (navy): e.g. `bg-base` (or a dark surface token), `border-secondary`, header divider with secondary. Copy button already migrated to shared Button in Step 2.4. Keep code/logs/error text semantics (e.g. red for error, gray for logs).
- **MarketDataChart / TimeSeriesChart:** Container and header follow panel/card rules (theme border, surface background). Legend and tooltips: readable text (theme text/muted); empty state minimal and low-color. No change to chart libraries or data logic; only surrounding chrome and text use theme.

### Step 3.4 — Forms and selects (outside shared Input)

**Refactor.** Any remaining raw inputs or selects that still use `focus:ring-blue-500` or `border-gray-300`:

- **ExperimentForm, MarketDataForm, agent run page, TrialMetricsTab,** etc.: Apply theme border and **accent focus ring** to all `<input>` and `<select>` (and any custom dropdown). Keep semantic red for validation/required.

### Step 3.5 — Links and back navigation

**Refactor.**

- **In-content links** (e.g. “View trial”, links to strategy/trial/run): Use **accent** (crimson) for default and hover (e.g. `text-accent hover:underline` or theme link class).
- **Back navigation:** Use **secondary** (navy) or muted style (already using Button ghost/link if migrated in Step 2.4); ensure it doesn’t compete with primary actions.

---

## Phase 4: Alerts, focus consistency, and polish

### Step 4.1 — Alerts and banners

**Follow current with small tweak.** Error (red), success (green), info (blue) boxes stay **semantic**. Keep classes like `bg-red-50 border-red-200 text-red-800` etc. Optionally slightly mute intensity so they don’t overpower the logo palette (e.g. same hues, lower saturation or lighter background). No structural change.

### Step 4.2 — Global focus states

**Refactor.** Any remaining `focus:ring-blue-500` or `focus:ring-2 focus:ring-blue-500` on buttons, inputs, selects, or links should be switched to **accent** (crimson) so focus is consistent. Grep for `ring-blue` and `focus:ring` and replace with theme accent ring.

### Step 4.3 — Inline spinners and shimmer

- **ExperimentForm** (and any other inline spinner): Use theme accent for the spinning part (e.g. `border-t-accent`), matching Loading component.
- **Shimmer:** Already handled in Step 1.1 (keep or retune to navy). Ensure AgentSessionsList “running” row still uses Badge with `shimmer={true}` and that `.shimmer` is still defined in `globals.css`.

### Step 4.4 — Typography and density

- **Follow current** unless you add one small enhancement: consider **monospace** for data-like content (IDs, code snippets, terminal output) in a few key places to reinforce CLI feel; use the existing Geist mono or a system mono. Not mandatory; spec says “consider.”
- **Layout density:** Slightly tighter spacing in lists/tables is acceptable if it improves “terminal” feel; avoid cramming. No large layout refactor.

---

## Summary: what stays vs what changes

| Area | Follow current | Refactor / change |
|------|----------------|-------------------|
| Tailwind v4, `@theme inline`, no tailwind.config | ✓ | — |
| Theme in `globals.css` only | ✓ | Centralize palette; logo tokens; single theme (no dark media query) |
| Root layout structure | ✓ | Shell/main use theme surface, not gray-100/gray-50 |
| Sidebar structure, logo, icons | ✓ | Theme base/navy; active state + blinking cursor |
| Semantic status colors (green/yellow/red/gray) | ✓ | Badge component centralizes mapping |
| Badge markup scattered in lists | — | Single Badge component; remove getStatusBadgeClass etc. |
| Button API and usage pattern | ✓ | New variants (ghost/link); theme accent/secondary; migrate raw buttons |
| Input/Loading props and structure | ✓ | Theme borders and focus ring; spinner accent |
| Cards/tables structure | ✓ | Theme borders and backgrounds instead of gray-* |
| Tabs structure | ✓ | Theme active/inactive; sufficient contrast |
| TerminalOutput structure | ✓ | Base/navy frame; Copy → Button |
| Links and back | ✓ | Accent for in-content links; secondary for back |
| Alerts (error/success/info) | ✓ | Keep semantic; optionally slightly muted |
| Icons | ✓ Do not replace | — |
| Shimmer | ✓ | Optional retune to navy; keep .shimmer class |

---

## Verification

After implementation:

1. **Visual:** Sidebar uses base (dark) and navy; content area is light (not too dark); tabs and primary actions use accent/secondary; badges look unchanged but come from one component.
2. **No regressions:** All existing flows (navigation, forms, lists, strategy/trial/run/agent pages) work; only styling and component source change.
3. **Theme single source:** Changing `--color-accent` or `--color-secondary` in `globals.css` updates buttons, links, focus rings, and sidebar without editing components.
4. **Badge/Button:** New status or button style is added in one place (Badge.tsx, Button.tsx) and reflected everywhere they’re used.

Use this prompt as a single, sequential checklist; complete Phase 1 before Phase 2, and so on, so that theme tokens exist before components and pages are migrated.

---

## Verification report (post-implementation)

### Summary table — status

| Area | Status |
|------|--------|
| Tailwind v4, `@theme inline`, no tailwind.config | ✓ Done. Theme in `globals.css` only. |
| Theme palette | ✓ `:root` has base, surface, surface-border, accent, secondary, text, text-muted; `@theme inline` maps them; no dark media query. |
| Root layout | ✓ Shell and main use `bg-surface`. |
| Sidebar | ✓ `bg-base`; active `bg-secondary`; blinking cursor (`.cursor-blink`) on active item; logo and icons unchanged. |
| Badge | ✓ Single `Badge.tsx` with status/type/consistent + shimmer; all lists use it; no `getStatusBadgeClass` etc. |
| Button | ✓ Primary accent, secondary navy, danger red, ghost; theme focus rings; raw buttons migrated. |
| Input/Loading | ✓ Theme border and `focus:ring-accent`; Loading spinner `border-t-accent`. |
| Cards/tables | ✓ Theme borders/backgrounds (`border-surface-border`, `bg-surface`, `text-text`, `text-text-muted`); StrategyParametersTab aligned. |
| Tabs | ✓ Theme tab bar and active/inactive (accent, text-muted); Button ghost for tab triggers. |
| TerminalOutput | ✓ `bg-base`, `border-secondary`, Copy → Button. |
| Links and back | ✓ In-content links (strategy/trial/run IDs) use `text-accent hover:underline`; back uses Button ghost. |
| Alerts | ✓ Semantic colors kept; borders muted to `*-100`. |
| Icons | ✓ Lucide icons unchanged. |
| Shimmer | ✓ `.shimmer` in globals.css; Badge `shimmer={true}` for running in AgentSessionsList. |

### Verification checklist

1. **Visual** — Sidebar uses base (dark) and navy (active); content area is light (`bg-surface`); tabs and primary actions use accent/secondary; badges unchanged visually, sourced from `Badge.tsx`.
2. **No regressions** — Navigation, forms, lists, strategy/trial/run/agent pages unchanged in behaviour; only styling and component source (Badge/Button/theme) changed.
3. **Theme single source** — `--color-accent` and `--color-secondary` in `globals.css` drive buttons, links, focus rings, and sidebar; no hardcoded blue/gray for those.
4. **Badge/Button** — New status or button style is added in `Badge.tsx` or `Button.tsx` and used everywhere via shared component.

### Optional / polish applied

- **Step 4.4:** Monospace (`font-mono`) on IDs and data-like content; slightly tighter table spacing (e.g. `px-5 py-3`, `py-2` headers).
- **StrategyParametersTab:** Theme tokens and density aligned with other panels (was missed in Step 3.1).
