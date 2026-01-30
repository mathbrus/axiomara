# UI Specification

Specification of UI improvements for the application under `/ui`.

---

## 1. Remove top header

**Goal:** Simplify the layout by removing the redundant header at the top of the UI.

**Current behavior:**
A header bar is rendered above the main content containing:
- Left: “DeepAlphaResearch.ai” title
- Right: “Welcome, Researcher” text and a placeholder avatar (“R”)

**Specification:**
- Remove this header from the UI entirely.
- **Implementation:**
  - In `ui/src/app/layout.tsx`: remove the `<Header />` usage and the `Header` import; adjust the layout so the main content area starts directly under the sidebar (no header row).
  - Delete `ui/src/components/layout/Header.tsx` (do not repurpose it).

**Result:** The top of the app shows only the sidebar and the main content area, with no “DeepAlphaResearch.ai” / “Welcome, Researcher” header bar.

---

## 2. Replace sidemenu title with app logo

**Goal:** Replace the text title in the sidebar with the app logo for a cleaner, more branded look.

**Current behavior:**
The sidebar (`ui/src/components/layout/Sidebar.tsx`) displays the title "DeepAlpha Research.ai" as an `<h1>` at the top of the menu.

**Specification:**
- Remove the "DeepAlpha Research.ai" title from the sidemenu.
- Replace it with the app logo. The logo does not exist in the UI yet; it will be added as **logo.png** (exact location TBD, e.g. `ui/public/logo.png` or equivalent static assets). The spec refers to this future asset as **logo.png**.
- **Implementation:**
  - In `ui/src/components/layout/Sidebar.tsx`: remove the `<h1>` containing "DeepAlpha Research.ai" and render an image instead, sourcing it from logo.png once that file is available. Preserve appropriate spacing/sizing so the logo fits the sidebar header area.

**Result:** The top of the sidebar shows the app logo (logo.png) instead of the text title.

---

## 3. Make the sidemenu thinner

**Goal:** Reduce the sidebar width so it uses less horizontal space and leaves more room for main content.

**Current behavior:**
The sidebar (`ui/src/components/layout/Sidebar.tsx`) is relatively wide for the amount of content it holds (logo area + nav links with icons and short labels).

**Specification:**
- Make the sidemenu thinner while keeping nav titles/labels **always readable** (no truncation or illegible text).
- Use **smaller text** than today for the sidebar content, so the sidebar can be narrower without cramping. On **very small screens**, do not shrink further if it would harm readability—prioritize readable titles over thinness (responsive behavior).
- **Implementation:**
  - In `ui/src/components/layout/Sidebar.tsx`: reduce the sidebar width and reduce font size / spacing so that labels remain fully readable. Use responsive width and/or font size so that on very small viewports the sidebar does not become unreadable (e.g. min width or larger text on small breakpoints). Avoid hardcoded pixel widths; prefer a width that fits content + “smaller than now” typography, with a fallback for small screens.

**Result:** The sidebar is thinner and uses smaller text, with more space for main content, while titles stay readable; on very small screens, readability is preserved.

---

## 4. Replace emojis with colorless, CLI-style icons

**Goal:** Replace the current colored emojis in the sidebar (and anywhere else they appear) with stylish, **colorless** icons that fit a future “CLI-like” overall style (monochrome, minimal, terminal-friendly).

**Current behavior:**
The sidebar nav in `ui/src/components/layout/Sidebar.tsx` uses emojis: 📊 (Dashboard), 📈 (Strategy), 📊 (Market Data), 🤖 (Agent). They are colorful and not aligned with a CLI/terminal aesthetic.

**Specification:**
- Icons must be **colorless** (single color, e.g. inheriting text color or a single neutral) so they work in a CLI-like theme.
- Icons must be **compatible with a CLI-like style**: simple, outline or line-based, no decorative colors or 3D effects.
- Replace every current emoji usage with the new icon set; keep the same mapping (Dashboard, Strategy, Market Data, Agent).

**Proposed concrete icons (sidebar nav):**

| Route        | Current | Proposed replacement | Rationale |
|-------------|---------|----------------------|-----------|
| Dashboard   | 📊      | **LayoutDashboard**  | Grid/overview; clear and minimal. |
| Strategy    | 📈      | **TrendingUp**       | Upward trend line; fits strategy/trading. |
| Market Data | 📊      | **BarChart3**       | Bar chart; distinct from Dashboard grid. |
| Agent       | 🤖      | **Terminal**        | Terminal/CLI; aligns with future CLI-like style. |

Use an **outline icon library** (e.g. **Lucide React** or Heroicons) so icons are single-color, scalable, and consistent. Render them in the same color as the sidebar text (e.g. `currentColor`) so they stay colorless and themeable.

**Implementation:**
- Add the chosen icon library to the UI (e.g. `lucide-react`).
- In `ui/src/components/layout/Sidebar.tsx`: replace the emoji strings in the `navigation` array with the corresponding icon components; render each icon with a single color (e.g. `className="… text-current"` or `size` + inherit color). Ensure the same icon set is used elsewhere in the app if emojis appear in other components.
- Scan the rest of `/ui` for any other emoji usage and replace with the same colorless icon set where appropriate.

**Result:** Sidebar and app use monochrome, outline-style icons that look consistent and are ready for a CLI-like visual style.

---

## 5. CLI-like overall theme (Mistral-inspired, not too dark)

**Goal:** Shift the overall feel of the app to be more **CLI-like** (terminal-inspired, minimal, developer-friendly), with a **Mistral-inspired** aesthetic—but **not too dark**: the app should feel crisp and readable, not heavy or purely dark-mode.

**Reference:** Mistral’s vibe is minimalist, terminal-first, with dark tones, clear typography, and optional warm/beige or subtle accent colors. Here we take that direction while keeping the UI **lighter than a full dark theme** (e.g. balanced contrast, lighter main content area, or soft charcoal instead of pure black).

**High-level proposed directions (to be detailed later):**

- **Color strategy**
  - Move away from generic gray/white toward a **CLI-inspired palette**: e.g. dark sidebar (charcoal / soft black) vs. a **lighter content area** (off-white, light gray, or very light warm tone) so the app doesn’t feel “all dark.”
  - Use **muted accents** where needed (e.g. borders, focus states, links)—aligned with Mistral’s restrained use of color rather than bright UI chrome.
  - Ensure **sufficient contrast** for accessibility and readability in both sidebar and content.

- **Typography**
  - Prefer **clear, readable** fonts for body and headings; consider **monospace** (or monospace accents) for data, code snippets, IDs, and terminal-like elements to reinforce the CLI feel.
  - Keep hierarchy simple and consistent with a minimal, “document-like” or “terminal output” feel.

- **Components and chrome**
  - **Panels, cards, tables:** subtle borders or light background separation (e.g. terminal “frame” feel) rather than heavy shadows or rounded blobs.
  - **Buttons and controls:** flat or lightly outlined, minimal decoration; focus on clarity and action.
  - **Sidebar:** already moving toward thinner, logo + icons (see improvements 2–4); align its colors and typography with the new theme.

- **Layout and density**
  - Slightly **tighter, more structured** layout where it helps (e.g. lists, tables) without cramming—reminiscent of terminal density and alignment.
  - Consistent spacing and alignment; avoid “floating” or overly padded blocks.

- **Icons and imagery**
  - Already covered by improvement 4 (colorless, outline icons); ensure any new imagery (e.g. empty states, illustrations) stays monochrome or low-color and consistent with the CLI style.

**Out of scope for this high-level spec:** Exact hex values, font names, component-by-component specs, or dark/light mode behavior—to be detailed in a later pass.

**Result:** The app feels more CLI-like and Mistral-inspired: minimal, clear, terminal-friendly, with a balanced palette that stays readable and “not too dark.”

---

*Further UI improvement items can be added below.*
