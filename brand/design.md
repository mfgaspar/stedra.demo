# Hitachi Digital Services application design guidelines

These guidelines define the visual and interaction design for the application. They combine Hitachi Digital Services (HDS) brand requirements with the observed OFE interface patterns. They are design guidance, not an agent skill, implementation procedure, or prompt.

## Brand and application design

Hitachi Digital Services is part of the Hitachi Group. Represent the HDS brand as part of Hitachi, not as a separate or superior company. Use supplied, approved logo artwork; do not redraw, recolor, crop, distort, or place a logo in a badge or colored box.

HDS brand requirements govern identity, logo usage, brand colors, and typography. Preserve OFE's measured application patterns—layout, spacing, control sizing, borders, and restrained motion—where they do not conflict with those requirements. Do not carry forward the previous warm-paper palette, Archivo typeface, or JetBrains Mono for general interface chrome.

## Color

Use only the HDS palette below. White is the default page background. Near-black is the default text color. Use red sparingly to direct attention; crimson is the accessible choice for larger red fills and text-bearing primary actions. Keep red to a small share of the overall interface, approximately 15–20% at most.

| Token | Value | Application use |
| --- | --- | --- |
| `hds-red` | `#FA000F` | Small accents, section labels, icons, rules, and emphasis |
| `hds-crimson` | `#CC0000` | Larger brand fills and primary actions with white text |
| `hds-ink` | `#222222` | Headings, body text, and dark interface surfaces |
| `hds-dark-grey` | `#4D4D4D` | Supporting text and captions |
| `hds-mid-grey` | `#737373` | Metadata and secondary labels |
| `hds-light-grey` | `#B3B3B3` | Borders and dividers |
| `hds-pale-grey` | `#D9D9D9` | Subtle panel or card fills |
| `hds-off-white` | `#F4F4F4` | Alternate surfaces and callout fills |
| `hds-white` | `#FFFFFF` | Default page and card surfaces; text on dark or red fills |
| `hds-black` | `#000000` | High-contrast logo artwork only |

Use red and crimson for meaningful brand emphasis, never as decoration without purpose. Do not use yellow, green, blue, purple, or colors outside this palette. Do not use bright red text on white for small text; check contrast for all text, icons, controls, and focus indicators. Use neutral text and icon cues alongside color so status is never communicated by color alone. Do not introduce colored success or information tints.

## Typography

Use **Hitachi Sans** for application headings, body text, and interface labels. Load the supplied font when it is included and available to the application; otherwise use the fallback stack `Arial, Calibri, sans-serif`. Never use serif or decorative typefaces.

Use a monospace face only for code, terminal content, or values whose fixed-width alignment is useful. Monospace is not the typeface for navigation, buttons, form labels, or running prose.

| Role | Typeface | Size / line height | Weight |
| --- | --- | --- | --- |
| Display | Hitachi Sans | 36px / 44px; 28px / 34px on narrow screens | Bold |
| Heading | Hitachi Sans | 24px / 30px | Bold |
| Subheading | Hitachi Sans | 18px / 24px | Bold |
| Body | Hitachi Sans | 16px / 24px | Regular |
| Supporting body | Hitachi Sans | 14px / 20px | Regular |
| Action and UI label | Hitachi Sans | 14px / 20px | Bold |
| Compact UI label | Hitachi Sans | 12px / 16px | Bold |
| Caption | Hitachi Sans | 10px / 14px | Regular |

Use the scale consistently and preserve clear hierarchy. Use tabular numerals for costs, durations, counts, and other comparable values. Do not use all-caps for body text, underline headings or body copy, or apply gradients, outlines, or shadows to text.

## Layout and spacing

Keep the interface task-focused and uncluttered. Use whitespace to distinguish content rather than adding decorative sections or competing chrome. Align elements to a consistent grid and shared edges.

- Use a 55px header band as the application frame.
- On wide screens, use a fluid main region up to 1400px, centered with 24px page margins.
- Use a 640px single-column width only for form layouts where that pattern is appropriate; it is an observed OFE form pattern, not a universal page width.
- Keep navigation and secondary chrome subordinate to the main task.
- Preserve the measured desktop patterns where suitable, and verify responsive behavior at the application's supported viewport sizes before shipping.

```yaml
spacing:
  gutter-xs: 4px
  gutter-sm: 8px
  gutter-md: 16px
  gutter-lg: 24px
  gutter-xl: 32px
  section: 48px
  page-margin: 24px
```

## Surfaces, borders, and shapes

Establish hierarchy with surface contrast and thin borders. Avoid drop shadows, blur, glass effects, and gradients. Use white and off-white for surfaces, with pale grey for subtle grouping.

- Use a 1px light-grey (`#B3B3B3`) border for panels, dividers, and controls; use stronger contrast only where needed to identify an interactive edge.
- Use a 4px radius for buttons, inputs, selects, and compact badges.
- Use 7px or 12px radii for structural containers where grouping benefits from softer corners.
- Reserve circular shapes for avatars.

## Actions and controls

- Use crimson (`#CC0000`) with white text for a prominent primary action; use bright HDS red (`#FA000F`) for small accents rather than small text on a red fill.
- Use white or off-white with near-black text and a visible border for secondary actions. Use transparent, near-black text for low-emphasis actions.
- Include only one primary action in an action row.
- Use 12px 20px padding for buttons and 12px 16px for inputs. Keep controls at least 44px tall on touch viewports.
- Use white input surfaces, near-black text, a 1px light-grey border, and a 4px radius. Labels remain visible independently of placeholders.
- Provide clear hover, disabled, error, and keyboard-focus states. Use a visible, high-contrast focus indicator; do not rely on color alone for errors or status.
- Keep disabled actions neutral. Do not use red to suggest an active destructive action when it is unavailable.

## Imagery and iconography

Use imagery only when it supports the task or communicates real product context. Prefer authentic, purposeful photography over generic decorative imagery; do not crop faces awkwardly or use illustrations that conflict with the brand.

Use clean geometric line icons with a consistent stroke weight. HDS red may be used for small, meaningful icon accents; neutral icons are preferred for routine interface actions. Avoid filled or 3D decorative icon styles.

## HDS logo assets

Use the supplied artwork in `./assets/`; prefer the updated lockups for application branding. Use landscape wordmarks for headers and wide spaces, and vertical wordmarks where the available space is narrow. Use the black lockup on light surfaces and the white lockup on dark or crimson surfaces. Keep the logo clear and legible, with its proportions intact and without competing imagery behind it.

- Full lockup on light surfaces: `Hitachi_HitachiDS_Black_Updated.png`
- Full lockup on dark or crimson surfaces: `Hitachi_HitachiDS_White_Updated.png`
- Landscape HDS wordmarks: `HDS_Wordmark_Land_Bold_Mono_RGB.png`, `HDS_Wordmark_Land_Reg_Mono_RGB.png`
- Vertical HDS wordmarks: `HDS_Wordmark_Vert_Bold_Mono_RGB.png`, `HDS_Wordmark_Vert_Reg_Mono_RGB.png`
- Hitachi corporate marks: `Hitachi_Logo_Black.png`, `Hitachi_Logo_Red.png`, `Hitachi_Logo_White.png`

Do not combine a Hitachi corporate mark and HDS wordmark into a new lockup. Use the supplied full lockup when both brands need to appear together.

## Motion

Keep interaction feedback brief and purposeful. Use approximately 150ms color or background transitions with `cubic-bezier(0.4, 0, 0.2, 1)`. A drawer may use a 200ms entrance transition with `cubic-bezier(0.2, 0, 0, 1)`. Do not add looping decorative motion, and respect reduced-motion preferences.

## Voice and interface copy

Use a confident, clear, and inviting voice. Be direct, factual, inclusive, and active; lead with the user's outcome rather than a boast. Use sentence case and concise labels. Start action labels with a verb. Use “Powering…” for appropriate brand or editorial section labels, not as a requirement for routine navigation or operational actions.

## Avoid

- Using colors outside the HDS palette or spreading red across large areas without purpose.
- Using generic dark navy, warm-paper, or blue/green status color systems.
- Using Archivo or JetBrains Mono for general headings, prose, or interface chrome.
- Using shadows, text effects, gradients, decorative visual effects, or generic imagery without context.
- Reconstructing, recoloring, or inventing logo lockups.
- Treating unmeasured responsive behavior as established; verify it in the application.
