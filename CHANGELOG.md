
PF-0106 — Seamless Cleanup: Fix Blending The Center Instead Of The Edges
------------------------------------------------------------------------
Fixed:
• Reported with screenshots: a tile with a centered plant motif showed an
  obvious bright blur streak through the middle after Seamless Cleanup.
  Root cause: the wrap-offset technique always blends at the tile's
  mathematical center, which is fine for uniform textures but wrong for
  game tiles, which very often have centered "hero" artwork instead.
• Fix: shift the blended result back by the same offset before returning.
  Offsetting by half twice is a full wrap (no-op) for untouched content, so
  it returns to its exact original position; the part that WAS blended
  lands back at the tile's real edges instead of staying in the middle.
  Center now stays untouched (max 2/255 diff — rounding noise, not a
  visible change); real blending (up to 42/255) confined to the edges.
• Updated the Seamless tab's help text to describe the corrected behavior.

Verified:
• Reproduced the exact bug on a synthetic tile with a bold centered motif,
  confirmed old code streaks it and new code doesn't.
• Re-confirmed real edge-seam improvement still works on the original
  cobblestone test tile — this is a targeting fix, not a strength reduction.
• All PF-0105 edge cases re-tested and passing; full 60-check regression
  suite still 60/60.

PF-0105 — Tile Studio: Seamless Cleanup + Seamless Preview
---------------------------------------------------------------
Added:
• Seamless Cleanup: new Repair Toolbox tab, offset-and-blend technique
  (moves the tile's edge seam to a cross through the center via wrap
  offset, softly blends only that band). Strength + Blend Width controls.
  New pipeline stage, runs right after Pixel Snap/Smart Downscale.
• Seamless Preview: new Canvas toolbar toggle that tiles the current result
  in a real-pixel-size repeating background, independent of the normal
  compare-slider view, so seams are visible directly.

Backend: palette_service.py gained seamless_cleanup_rgba(); main.py gained
3 Form fields, a pipeline stage, and X-PF-Seamless-* headers.
Frontend: new tab/pane/pipeline-card, new canvas button + overlay div,
setMainCanvasViewMode extended with a 3rd mode, 3 new form fields on both
/api/process call sites.

Verified:
• Algorithm tested on real tile images (visual before/after seam
  comparison) plus edge cases: strength=0 exact match to pure offset, tiny
  images, full transparency, odd sizes, max strength — all pass.
• Full 60-check regression suite still 60/60 — no disruption to existing
  features.
• Rendered in real headless Chromium: new tab overflow-free, Seamless
  Preview toggle shows/hides correctly both directions, full 10-tab
  regression re-run clean, pipeline counter auto-picked-up the new stage
  (4/12), zero JS errors.

PF-0104 — Repair Toolbox Overflow, Actually Verified This Time
-------------------------------------------------------------------
Changed:
• PF-0103 missed a third layer: Alpha/Orphan/Edge/Morphology/Jaggy Cleanup's
  rows carry an extra .repair-two-control-row class with its own later,
  !important, ~390px-minimum override that beat the PF-0103 fix. Changed
  it to repeat(2, minmax(0, 1fr)) !important, same pattern as everywhere
  else.
• This time verified with a real headless-Chromium render (Playwright) of
  the actual index.html/styles.css/JS — clicked through all 9 Repair
  Toolbox tabs and measured real DOM bounding boxes against the container
  edge, rather than reasoning from CSS alone. Before: 5 panes measured a
  real 32px overflow. After: 0px overflow on all 9 tabs at the viewport
  width the reported screenshots were taken at. A ~2-4px rounding artifact
  remains at narrower (1300-1440px) viewports — confirmed via screenshot
  it doesn't visibly clip anything.
• Bumped version footer to "Web v0.39 · PF-0104" and cache-bust markers.

PF-0103 — Repair Toolbox Overflow Fixed At The Root
-------------------------------------------------------
Changed:
• Found and fixed the actual cause of the recurring Repair Toolbox cutoff
  (Alpha, Orphan, Edge, Morphology, Jaggy Cleanup, plus Pixel Snap's top
  row and the new Grid Offset row): a generic .repair-tool-inline rule
  added in PF-0045 sets 3 columns with ~550px of combined hard minimums,
  guaranteed to overflow the ~380-400px Repair Toolbox panel. Changed it to
  repeat(3, minmax(0, 1fr)) plus min-width:0 on child labels — the same
  flexible-column pattern Resize/Palette/Palette Lock already used
  successfully via their own per-pane overrides, now the shared default.
• Discovered and removed a dead rule along the way: PF-0046's Orphan
  Cleanup fix set grid-template-columns without !important, so the later
  generic !important rule always silently overrode it — the "fix" never
  actually took effect. Replaced with a comment explaining why, since the
  root-cause fix above makes it unnecessary.
• Bumped version footer to "Web v0.38 · PF-0103" and the ?v= cache-bust on
  styles.css + all 5 split JS files.

Not changed:
• Resize, Palette, and Palette Lock panes' own per-pane overrides left in
  place (now redundant with the generic fix, but harmless — same values).
• CSS brace count verified balanced before/after.

Why this approach:
• Pane-by-pane patching is how this happened in the first place — some
  panes got fixed, one got a fix that silently didn't work, several never
  got touched. Fixing the shared base rule covers every current and future
  Repair Toolbox pane with no per-pane step to remember.

PF-0102 — Palette Lock Overflow Fix + Version Footer Bump
------------------------------------------------------------
Changed:
• Palette Lock pane's two toggle buttons were overflowing the Repair
  Toolbox panel (base .repair-tool-inline grid assumes ~220px-minimum
  columns, too wide for 2 toggles in the narrow sidebar). Applied the same
  per-pane CSS override pattern PF-0046 already used for Resize/Orphan/etc:
  [data-repair-pane="lock"] .repair-tool-inline now uses 2 flexible
  (minmax(0,1fr)) columns instead of the base 3-column fixed-minimum grid.
• Version footer ("Web v0.36 · PF-0044") had been stale since before
  PF-0045 — it's a hardcoded string in index.html, not auto-synced with
  this changelog. Bumped to "Web v0.37 · PF-0102" and bumped the ?v=
  cache-busting query string on styles.css and all 5 split JS files so the
  browser actually fetches the fixed CSS instead of a stale cached copy.

Not changed:
• No other pane's layout touched — verified CSS brace count balanced and
  HTML fieldset/script tag counts unchanged (9/9 fieldsets, 5/5 scripts)
  before and after.

PF-0101 — Palette Lock/Import, Dithering, Manual Grid-Offset Nudge
--------------------------------------------------------------------
Added:
• Palette Lock / Import (new Repair Toolbox tab): paste or import a fixed
  list of hex colors (any mix of "#RRGGBB", "RRGGBB", 3-digit shorthand,
  separated by commas/spaces/newlines) and every visible pixel snaps to the
  nearest color in that exact list — for matching a game's existing palette
  or a classic system palette, rather than letting auto-quantize pick its
  own N colors. Transparent pixels pass through untouched, same as the
  existing Color Cleanup quantize.
• Dither toggle, only meaningful (and only enabled in the backend) while
  Palette Lock is on: applies Floyd-Steinberg dithering across the locked
  palette to simulate in-between tones from a fixed, limited color set.
  Verified empirically that Pillow's dither flag has zero effect on the
  existing auto-quantize path in this Pillow build — dithering only ever
  does something against a fixed palette, so it lives here, not as a
  separate toggle on Color Cleanup.
• Grid Offset X / Y nudge (added to the existing Pixel Snap tab): 0..w-1 /
  0..h-1 pixel shift applied to the sampling window before Pixel Snap's and
  Smart Downscale's BOX downsample, for sprites where the detected or
  manually-chosen grid size is correct but starts a pixel or two off from
  the art's real cell boundaries. Canvas size is unchanged — the shift only
  affects which source pixels get grouped into which output cell.

Backend (PixelFactory-Web/backend/services/palette_service.py):
• New: apply_grid_offset_rgba, parse_hex_palette, quantize_to_fixed_palette_rgba.
• smart_downscale_rgba and pixel_snap_rgba gained optional grid_offset_x /
  grid_offset_y keyword args (default 0 — see "Not changed" below).

Backend (PixelFactory-Web/backend/main.py):
• /api/process gained 5 new optional Form fields: grid_offset_x,
  grid_offset_y, palette_lock_enabled, palette_lock_colors,
  palette_lock_dither.
• New Palette Lock pipeline stage runs right after Palette Normalize (same
  slot logic as the other opt-in cleanup stages).
• New response headers: X-PF-Grid-Offset-X/Y, X-PF-Palette-Lock,
  X-PF-Palette-Lock-Colors, X-PF-Palette-Lock-Dither, X-PF-Step-Palette-Lock.

Frontend:
• New "Palette Lock" tab/pane in the Repair Toolbox (frontend/templates/index.html),
  new "Palette Lock" card in the Processing Pipeline manager grid, and Grid
  Offset X/Y number inputs + Reset button added to the Pixel Snap pane.
• frontend/static/js/01_palette-lab.js: new DOM refs, parsePaletteLockColors()
  (client-side mirror of the backend's tolerant hex parser, for a live swatch
  preview with no round trip), pipeline stage wiring for "lock", and the 5 new
  form fields added to both /api/process call sites (live preview + save/export).
• frontend/static/styles.css: small addition for the palette-lock textarea and
  swatch preview row. Nothing else touched.

Not changed:
• Every existing function's behavior at default parameters (grid_offset=0,
  palette lock off) — reverified against the full 18-function/60-check
  regression suite from PF-0100.1, still 60/60 identical after these
  additions.
• No existing UI element, tab, or route field removed or renamed.

How this was verified:
• Palette Lock: confirmed output uses ONLY colors from the supplied list
  (plus untouched transparency) on a real project image; caught and fixed a
  padding bug during testing where unused palette slots could out-compete
  real colors for near-black pixels — padding now repeats the last real
  color instead of defaulting to black.
• Dither: confirmed dithered output differs from flat output and still
  stays within the locked palette.
• Grid offset: confirmed output changes vs. offset=0 and canvas size never
  changes, including at out-of-range offsets (clamped, not crashed).
• All 5 split JS files still pass node --check after edits; index.html
  fieldset/button tag counts balanced before and after (9/9, 100/100).
• Full regression suite (18 functions × real project images) still 60/60
  identical — this feature work did not disturb the PF-0100.1 refactor.

PF-0100.2 — app.js Split Into Load-Ordered Files
-------------------------------------------------
Changed:
• frontend/static/app.js (4,224 lines, one file) split into 5 files under
  frontend/static/js/, loaded via 5 <script> tags in index.html in the same
  order the code originally ran in:
    00_shared-init.js          (nav, comfy status, reload UI)
    01_palette-lab.js          (Palette Lab: pixel snap, compare, cleanup UI)
    02_generation-studios.js   (Character Studio + Tile Studio generation UI)
    03_asset-browser-export.js (Asset Browser, selection, export panel)
    04_image-viewer.js         (fullscreen image viewer modal)
• Kept the existing ?v=pf0044_palette_lab_v2 cache-busting query string on
  all 5 tags.

Not changed:
• No function, variable, or event-listener logic changed at all — this is a
  straight cut of the original file at natural section boundaries (right
  before each section's own const/let block), with no reordering.
• Verified: concatenating the 5 files back together in load order reproduces
  the original app.js byte-for-byte (same MD5). Each file individually
  passes `node --check` (valid standalone syntax — proves no split cut
  through the middle of a function or statement).
• No backend changes in this pass.

Why:
• app.js had grown to 4,224 lines of global-scope functions with no way to
  tell which section owned what. This is step 1 (safe reorganization only).
  Actual encapsulation (ES modules, explicit dependencies) is a deliberately
  separate future step — see PF-0100.2_REFACTOR_NOTES.md.

Notes:
• Delete or rename the old frontend/static/app.js after confirming this
  works — index.html no longer references it, but leaving it in place is
  harmless clutter, not a functional risk.
• This could NOT be regression-tested the same rigorous way as PF-0100.1
  (no headless browser/DOM available here) — please click through Palette
  Lab, Character Studio, Tile Studio, Asset Browser, export, and the image
  viewer once before trusting it fully.

PF-0100.1 — Palette Lab ProcessingService Extraction
-----------------------------------------------------
Changed:
• Moved all 18 Palette Lab pixel-processing functions out of
  PixelFactory-Web/backend/main.py into a new
  PixelFactory-Web/backend/services/palette_service.py (PaletteLabService).
• main.py now calls palette_lab_service.<method>() instead of bare
  module-level functions. main.py dropped from 1,359 to 804 lines.
• _read_image / _png_response stayed in main.py (HTTP request/response glue,
  not Palette Lab domain logic).

Not changed:
• No algorithm, tolerance, or default-value changes. This is a pure move —
  verified byte-identical against the pre-refactor code on real project
  images (Incoming/Accepted Tiles + Characters) across every moved function
  and representative settings. See PF-0100.1_REFACTOR_NOTES.md.

Why:
• docs/03_ARCHITECTURE.md has described Asset/Workspace/Export Service +
  Comfy Bridge as the backend shape for a while, but Palette Lab logic was
  still living directly in the route file. This brings it in line with that
  doc and with the AssetService/ExportService/WorkspaceService pattern
  already used elsewhere in backend/services/.

Notes:
• Backend changed; restart the server after pulling this.
• No frontend changes in this pass. app.js is untouched.

PF-0032
-------
Added:
• Jaggy Cleanup v1 with optional strength control.
• Backend stair-step edge repair pass for obvious diagonal jag artifacts.
• Diagnostics, Pixel Report, and pipeline manager reporting for Jaggy Cleanup.

Changed:
• Version/cache markers updated to PF-0032.

Notes:
• Backend changed; restart terminal/server after installing this patch.

PF-0029
--------
Added:
- Alpha Cleanup repair tab in Palette Lab.
- Opt-in alpha threshold control for cleaning weak transparent fringes.
- Native backend alpha cleanup pass that removes near-transparent pixels and hardens nearly-opaque pixels.
- Alpha Cleanup diagnostics in Cleanup Diagnostics and Pixel Report.

Changed:
- Version/cache markers updated to PF-0029.

Safety:
- Alpha Cleanup is off by default.
- No Asset Browser changes.


PF-0028
--------
Added:
- Smart Downscale requested/applied state reporting.

Fixed:
- Smart Downscale diagnostics now match the toggle state.
- Added backend headers for requested/applied/grid status.

Changed:
- Version/cache markers updated to PF-0028.


## PF-0027 - Smart Downscale v1

Added:
- Optional Smart Downscale toggle in Palette Lab Resize tools.
- Backend smart downscale pass using detected grid size.
- Smart Downscale diagnostics in Cleanup Diagnostics and Pixel Report.

Changed:
- Version/cache markers updated to PF-0027.

Notes:
- No Asset Browser changes.
- Smart Downscale is opt-in and can be reverted independently.


## PF-0026 - Unified Pixel Report

Added:
- Unified Pixel Report panel for Palette Lab processing results.
- Source/output/sprite size, detection, palette, cleanup, transparency, and performance sections.
- Pipeline receipt chips for Pixel Snap, Palette Quantize, Palette Normalize, Orphan Cleanup, Edge Cleanup, Alpha Preserve, and Resize.

Changed:
- Updated version/cache markers to PF-0026.

Safety:
- UI/reporting only. No processing or Asset Browser changes.


## PF-0025 - Version Display Sync

Changed:
- Updated sidebar app label from PF-0022 to PF-0025.
- Updated static cache-busting query strings for app.js and styles.css.

Fixed:
- Prevented the UI from showing an older patch number after PF-0024 was installed.

## PF-0023 - Processing History Panel

- Added a local Palette Lab processing history panel.
- Shows timestamp, filename, source/output size, color counts, changed percent, and processing time for recent preview runs.
- No Asset Browser changes.


## PF-0022 - Image Metadata Inspector
- Added image metadata panel to Palette Lab.
- Reports source/output size, detected grid, sprite estimate, palette color counts, and transparency percentage.
- Added safe processing headers for metadata without changing cleanup behavior.

## PF-0019.8 - Palette Normalize Repair Stage

- Added native Palette Normalize as the next Repair Pipeline feature.
- Palette Normalize merges near-identical AI color noise without forcing a tiny palette target.
- Added Normalize On/Off and tolerance control inside the Palette toolbox tab.
- Backend now supports `palette_normalize` and `normalize_tolerance` in `/api/process`.
- History now records normalize tolerance when used.
- Updated cache/version labels to PF-0019.8.

## PF-0019.7 - Auto Update Toolbar + Orphan Cleanup Foundation

- Removed the redundant Preview tab from the Repair Toolbox.
- Moved Auto-update into the Canvas toolbar beside Update.
- Added native Orphan Cleanup as the next Repair Pipeline feature.
- Added conservative backend orphan-pixel cleanup with sensitivity control.
- Kept Orphan Cleanup off by default so artists can opt into it per asset.
- Updated cache/version labels to PF-0019.7.


## PF-0019.6 - Palette Lab v2 UI refactor
- Rebuilt Repair Toolbox as a compact tabbed tool-options panel.
- Moved Preview/Transparency controls into canvas toolbar.
- Removed redundant visible Apply Preview and Download PNG from canvas toolbar.
- Kept project/file actions in the Palette Lab sidebar.
- Made canvas the hero workspace with tighter header/tool spacing.
- Added fixed bottom status footer and compact Pipeline/History drawers.

## PF-0019.4 - Palette Lab layout + canvas stability
- Compressed the Palette Lab page header so the canvas starts higher and gets more workspace.
- Added a persistent bottom Palette Lab status footer for preview/load/save messages.
- Kept asset identity and save/load controls in the left Palette Lab sidebar.
- Tightened collapsed Pipeline/History spacing so they stop wasting vertical room.
- Improved main canvas 1:1 sizing by aligning source/processed views against a shared actual-size canvas.
- Updated cache/version labels to PF-0019.4.

## PF-0019.1 - Palette Lab canvas controls cleanup

- Moved Palette Lab diagnostics into the main Canvas header as compact chips.
- Moved Apply Preview into the Canvas toolbar beside Update Preview.
- Removed the visible duplicate Force Update action from Repair Toolbox.
- Kept Repair Toolbox focused on tool controls only.
- Added scroll-position protection so Palette Lab toggles do not jump the page to the bottom.

## PF-0019.0 - Palette Lab single-canvas consolidation

- Consolidated Palette Lab around one primary Canvas instead of duplicate Original/Processed/Compare work areas.
- Reframed fullscreen compare as inspection mode only.
- Moved editing controls back to the main Palette Lab repair toolbox.
- Added canvas toolbar actions for Fit, 1:1, Grid, Difference, Inspect, Update Preview, and Download.
- Converted Processing Pipeline into compact chips with an expandable detail view.
- Kept History collapsed as an undo-style timeline foundation.


## PF-0018.10 - Palette cleanup diagnostics

- Added native Pixel Snap cleanup diagnostics after processing.
- Backend now returns source/output color counts, changed-pixel count, changed percentage, detected grid, confidence, and resize scale.
- Palette Lab readout now shows Colors, Pixels Changed, and Resize so users can understand what the cleanup actually did.

## PF-0018.9 - Native Pixel Snap detection pass
- Improved Palette Lab's native Pixel Snap auto-detection using image reconstruction scoring instead of only canvas-size guessing.
- Backend now returns detected grid, confidence, palette target, and resize scale with every Palette Lab process result.
- Pixel Snap readout now shows processed-result metadata after Update Preview and falls back to estimated values before processing.
- Kept the workflow native to Pixel Factory; no external Pixel Snapper UI, web server, or route dependency was added.

## PF-0018.8 - Palette Lab apply preview flow
- Added Apply Preview so processed output can become the active Palette Lab canvas without immediately saving.
- Save / Save As / Download can now use either the current processed preview or an applied unsaved canvas.
- Applying a preview marks the canvas as unsaved and keeps the current accepted asset relationship intact.
- Saving a Palette Lab result promotes the saved image back into the active canvas and clears stale processed-preview state.
- Kept Candidate generation separate from Palette Lab editing; Save As still creates accepted assets only.

## PF-0018.7 - Palette Lab save flow polish
- Added a native Save As dialog instead of the browser prompt.
- Save As now clearly creates a new accepted asset, never a temporary Candidate.
- Save now only overwrites accepted assets; Candidates and uploads must use Save As.
- Palette Lab now keeps source asset status clearer while editing and after saving.
- Added backend protection against overwriting Candidate assets from Palette Lab.

## PF-0018.6 - Palette Lab color cleanup clarity
- Added Original colors palette target so Palette Lab can keep the source palette without forced color reduction.
- Removed the visible Snap Colors toggle from the main Color Cleanup UI to reduce confusion.
- Color Cleanup now controls palette reduction while Pixel Snap controls grid cleanup.
- Prevented Palette Lab from jumping/scrolling to the bottom when toggles are clicked.
- Backend processing now treats palette color value 0 as keep original colors.


## PF-0018.5 - Palette Lab primary compare workflow
- Made the before/after compare panel the primary Palette Lab work canvas.
- Hid redundant Original/Processed panels while keeping their image state available internally.
- Renamed Discard Preview to Discard and made it reset the Palette Lab session.
- Moved Update Preview and Download PNG into the compare canvas header.
- Renamed Pixel Snap update action to Force Update.


## PF-0018.3 - Palette Lab tool toggle polish
- Polished Palette Lab tool toggles into consistent on/off pill buttons.
- Added green/red toggle states for Pixel Snap, Color Cleanup, Resize, grid, transparency, and auto-update controls.
- Tightened Pixel Snap tool layout so toggles sit with their related settings.
- Kept `.venv` excluded from release zip.


## PF-0018.2 - Palette Lab tool controls cleanup
- Moved Palette Lab load/upload flow into the main canvas header.
- Consolidated resize, palette, and Pixel Snap settings into the Pixel Snap tool panel.
- Replaced operation dropdown workflow with native on/off tool toggles.
- Made Original/Processed Fit and 1:1 controls center the preview viewport.


## PF-0018 — Palette Lab Editor Save Flow

- Replaced Palette Lab Candidate save flow with editor-style Save and Save As.
- Save now updates the currently loaded asset instead of creating a Candidate.
- Save As creates a new accepted asset with source/edit metadata.
- Palette Lab edits now preserve non-destructive history metadata on the asset.
- Renamed Operation Stack to Processing Pipeline for clearer editor language.


## PF-0017.7 — Palette Lab Save Result Flow

- Added native save flow for processed Palette Lab previews.
- Palette Lab results can now be saved as Candidate assets or saved and accepted immediately.
- Saved cleanup results preserve source asset context, Palette Lab operation settings, and cleanup tags.

## PF-0017.6 — Difference View and Pixel Inspector

- Added a Difference mode to the Palette Lab compare viewer.
- Added hover pixel inspector readout for original and processed pixels.
- Updated Pixel Factory version/cache labels.

## PF-0017.5 — Pixel Snap Grid Overlay and Workflow Compact

- Compacted Palette Lab History and Operation Stack when collapsed.
- Fixed grid overlay sizing so it follows the rendered image bounds instead of filling the empty preview area.
- Kept grid overlays out of the main Original/Processed preview cards.
- Updated Palette Lab version/cache label.


## PF-0017.4 — Pixel Snap Live Preview/Grid Polish

- Clarified Live Preview as Auto-update Preview.
- Auto-update Preview now actually controls automatic preview processing.
- Pixel Snap grid overlay is locked to the compare canvas while zooming/panning.
- Improved compare overlay refresh after zoom and compare layout changes.

## PF-0017.2 — Pixel Snap Engine UI

- Added Pixel Snap readout for detected grid, confidence, and palette target.
- Added optional grid overlay for Palette Lab previews and compare viewer.
- Added live preview toggle for Pixel Snap controls.
- Improved native Pixel Snap tool feedback inside Palette Lab.


## PF-0017.1 — Native Pixel Snap Panel

- Hardened Palette Lab process requests to avoid HTTP 422 payload mismatches.
- Added native Pixel Snap controls for grid size, strength, palette snapping, and alpha preservation.
- Improved Pixel Snap processing as a first-class Palette Lab cleanup tool.
- Added clearer processing errors from the backend.

## PF-0016.11 — Palette Compare Zoom Origin

- Improved Palette Lab compare viewer zoom origin so first zoom does not jump to the top-left.
- Kept compare canvas centered when smaller than the viewport.
- Reviewed Sprite Fusion Pixel Snapper as the target direction for Palette Lab pixel snap/repair integration.

## PF-0016.9 — Palette Compare Interaction Polish

- Removed the compare divider handle so the before/after line stays clean.
- Improved compare viewer wheel zoom so zooming anchors near the cursor instead of jumping to the top-left.
- Centered Palette Lab actual-pixels preview mode so images do not snap left when switching modes.


## PF-0016.8 — Palette Lab Workflow and Live Editing Foundation

- Simplified Palette Lab sidebar asset loading into a single current asset / change asset flow.
- Added automatic preview refresh when Palette Lab processing controls change.
- Added compare viewer keyboard shortcuts and panning foundation.
- Polished before/after compare slider handle.

## PF-0016.7 — Palette Compare Zoom Fix

- Fixed compare viewer zoom so before/after layers scale together.
- Added output resolution feedback after Palette Lab processing.
- Made processed preview history include operation, palette color count, and resize scale.
- Tightened compare viewer behavior so resize/palette changes are easier to confirm.


## PF-0016.5 — Palette Lab Live Compare Polish

- Renamed routed workspace wording to clearer Asset from Browser language.
- Added finer palette color options from 2 through 24 colors.
- Expanded Palette Lab compare viewer to use nearly the full screen.
- Added Ctrl/Shift + mouse wheel zoom inside the compare viewer.
- Compare viewer controls now auto-update the processed preview with a short debounce.
- Tightened compare viewer controls so they no longer take excessive vertical space.


## PF-0016.3 — Palette Compare Cleanup

- Palette Lab no longer auto-loads the previous workspace just by opening the page.
- Renamed workspace loading action to Load Current Workspace.
- Added a dedicated full-screen Palette Lab compare viewer.
- Compare viewer includes resize, palette color, and operation controls.
- Compare preview keeps original and processed images aligned for before/after review.

## PF-0016.1 — Palette Lab Workspace Workflow

- Added current workspace metadata cards for type, status, recipe, and resolution.
- Added saved/modified dirty state for Palette Lab previews.
- Added Palette Lab history list for load/process/download/discard actions.
- Added an operation stack foundation for palette reduction, resize, and future cleanup tools.
- Added before/after compare panel with slider after processing.
- Added Download Result and Discard Preview workspace actions.

## PF-0016 — Palette Lab Workspace Foundation

- Upgraded Palette Lab into a clearer workspace/canvas foundation.
- Added loaded asset state inside Palette Lab.
- Added Palette Lab workspace action card with Browse Assets and New Tile shortcuts.
- Added cleanup tool dock for future Pixel Snap, Repair Bench, Chroma Key, and Edge Cleanup.
- Polished original/processed preview panels for workspace use.

## PF-0015.10 — Viewer and Selection Controls

- Empty Asset Browser space now clears the active selection.
- Image viewer now supports Download All for multi-image collections.
- Shift + mouse wheel now moves previous/next through selected viewer images.
- Updated cache-buster and version label.

## PF-0015.9 — Multi-select Action Polish

- Standardized multi-select inspector action button sizing.
- Renamed multi-select export action to Export Selected.
- Added View Images to the bottom selection bar.
- Hooked Exporter empty-state Browse Assets button to return to Asset Browser.
- Cleaned Candidate wording in multi-select status summaries.

## PF-0015.8 — Candidate Actions and Selection Viewer

- Renamed Clear Unsaved Candidates to Delete Unsaved Candidates in the UI.
- Added multi-selected asset thumbnail opening in the image viewer.
- Added previous/next controls and thumbnail strip for selected image viewer sets.
- Added Favorite Selected, Accept Selected, Download Selected, and Export actions to multi-select inspector.
- Continued user-facing candidate wording cleanup.

## PF-0015.7 — Selection Behavior Cleanup

- Normal asset clicks now exit multi-select mode and inspect only the clicked asset.
- Modifier-click remains the explicit multi-select behavior.
- Selection state clears when leaving Asset Browser unless routing into Exporter.
- Bottom multi-select bar no longer persists across unrelated studios.
- Centered the main Exporter action button.


## PF-0015.6 — Selection and Export Cleanup

- Removed confusing add/remove selection action from the single-asset inspector.
- Moved favorite/unfavorite into the inspector image overlay.
- Kept Asset Browser selection editing focused on Shift/Ctrl/Cmd multi-select.
- Simplified Exporter to one main export action after choosing Godot or Aseprite.
- Collapsed export paths/history/manifest information behind a details panel.
- Tightened accepted/candidate status badge styling.

## PF-0015.5 — Exporter selection cleanup

- Cleaned Exporter to use one focused export action for loaded selections.
- Removed redundant Export All Accepted and Clear Selection actions from the main Exporter panel.
- Kept Godot/Aseprite target choice inside the Exporter panel.
- Hid the bottom multi-select bar while viewing Exporter so selection routing does not duplicate Exporter controls.
- Removed Clear Selection from the multi-select inspector and added selected download/accept utility actions.

## PF-0015.4 — Exporter Panel Actions

- Added export target controls directly inside the Exporter selection panel.
- Added Export Selected, Export All Accepted, and Clear Selection actions to the main Exporter panel.
- Updated Exporter language from Incoming assets to Candidate assets.
- Kept Asset Browser export routing focused on sending assets into the Exporter.


## PF-0015.3 — Export Routing Cleanup

- Removed redundant direct Godot/Aseprite export setup buttons from Asset Browser inspector.
- Removed Asset Browser sidebar export target controls.
- Consolidated asset export flow through the Exporter panel.
- Added selected asset preview thumbnails and selection summaries to the Exporter panel.
- Kept Palette Lab single-asset routing separate from batch export routing.

## PF-0015.2 — Asset Multi-Select Foundation

- Removed the small Export checkbox pill from asset thumbnails.
- Added Shift/Ctrl/Cmd-click multi-select behavior in Asset Browser.
- Added selected asset highlighting and a bottom selection bar.
- Added multi-select Inspector summary with preview thumbnails, type/status counts, and tag summary.
- Multi-selected assets can now be routed into Exporter for Godot or Aseprite setup.
- Updated visible version label to PF-0015.2.

## PF-0015.1 — Export Routing and UI Control Polish

- Routed asset inspector export actions into the Exporter instead of exporting immediately.
- Selecting Godot or Aseprite export setup now loads the asset into the Exporter with the selected target.
- Improved dropdown/select contrast for dark theme consistency.
- Moved Repair Bench direction under Palette Lab as a future one-click repair/cleanup tool.
- Updated version label to PF-0015.1.

## PF-0015 — Global Design Foundation

- Added Start screen as the default application landing view.
- Added global icon navigation foundation.
- Added refreshed brand lockup and PF-0015 version label.
- Added shared design-system CSS tokens for the future Pixel Factory UI refresh.
- Cleaned the Asset Inspector action language around Palette Lab.

## PF-0014.6 — Reload UI Cache Control

- Added a top-bar Reload UI button beside the ComfyUI Check control.
- Reload UI appends a cache-busting timestamp query parameter so stale frontend files are easier to flush during local testing.
- Updated frontend asset cache-buster strings and visible PF version label to PF-0014.6.

## PF-0014.4 — Candidate Favorite and Cleanup Fix

- Fixed candidate cleanup so unsaved Candidate assets are deleted from metadata and image storage.
- Kept Accepted and Favorite assets safe during cleanup.
- Confirmed Favorite promotes Candidate assets to Accepted.
- Standardized tile asset storage folders to `Incoming/Tiles` and `Accepted/Tiles`.

## PF-0014 - Tile Studio Foundation

- Enabled Tile Studio navigation and first-pass UI.
- Added tile recipe loading and defaults.
- Added Tile Studio seed, size, batch, and steps controls.
- Added `/api/generate/tile` backend route.
- Tile generations now save as `tile` assets with metadata.
- First generated tile is sent to Workspace for Palette Lab cleanup.
- Kept Tile Studio focused on base tile candidates only; seamless cleanup, variations, masks, and tilesheets remain future work.

## PF-0013.3c - Selected Export UI Cleanup

- Fixed export checkbox click propagation so selection stays visible after card interactions.
- Moved card status badge to the top-left to avoid overlap with Export checkbox.
- Fixed inspector status badge stretching by resetting bottom/height constraints.
- Kept Asset Browser export actions while preserving existing Exporter page controls.

## PF-0012.3 — Favorite Click Reliability

- Fixed asset card star click handler.
- Added static cache busting for frontend assets.
- Routed inspector Favorite through the same toggle path.


## PF-0012 — UI Layout + Asset Filter Polish

- Moved ComfyUI connection into a compact global status bar.
- Added Asset Browser Favorites filter.
- Added dynamic Asset Browser headings based on filter.
- Fixed favorite badge overlap on asset thumbnails.
- Random seed now fills the seed input immediately.
- Tightened sidebar overflow behavior.


## PF-0011 - Generation Settings Fix

- Added Pixel Factory-side random seed resolution.
- Saved actual seed instead of `-1` in generated asset metadata.
- Added Use Random Seed and Reuse Last Seed controls.
- Character Studio now displays the actual seed returned by generation.
- Comfy KSampler is now patched with a fixed actual seed for reproducibility.
- Kept generation sizes locked to safe square values.

# Changelog

## PF-0016.4 — Palette Lab workflow clarity

- Renamed workspace language to routed asset / loaded canvas for clarity.
- Made Palette Lab processing action more prominent.
- Removed redundant disabled repair-tools sidebar button.
- Synchronized compare viewer controls with Palette Lab sidebar controls.
- Tightened compare modal control layout and image alignment.


## PF-0008 — Workspace Pipeline

- Added temporary Workspace service.
- Character Studio now sends the latest generated image into Workspace.
- Palette Lab can load Workspace directly.
- Asset Browser can set an asset as Workspace.
- Added automatic ComfyUI status check on page load.
- Added Palette Lab Fit / Actual Pixels preview mode.


## v0.7 / PF-0007 — Recipe Framework

- Added data-driven recipe framework.
- Added Character, Tile, and Repair recipe examples.
- Added Pixel Factory Default style preset.
- Added backend services: RecipeService, WorkflowService, EngineService, AssetService.
- Character Studio now loads defaults from `character.default`.
- Character generation metadata now records recipe id and resolved prompt.
- Accepted assets no longer show the Accept button in the inspector.


## v0.6 - Asset Browser

- Added Asset Browser page.
- Character generations now save into `PixelFactory-Projects/default/Incoming/Characters`.
- Added metadata JSON per generated asset.
- Added Accept, Download, Delete, and Send to Palette Lab actions.
- Pixel Factory now starts organizing outputs instead of only showing loose images.


## v0.5 - Comfy Connector
- Added PixelFactory-Web Character Studio.
- Added ComfyUI connection check.
- Added backend Comfy client.
- Added UI workflow to Comfy API prompt converter for current Flux GGUF LoRA workflows.
- Added `PixelFactory-Web/workflows/character.json` and `tile.json` as data workflows.
- Palette Lab remains deterministic.

## v0.4 - Web Scaffold
- Added FastAPI web application scaffold.
- Added Palette Lab web UI.

## v0.1-v0.3
- Early Comfy workflow experiments and desktop app prototype.

## PF-0009 — Universal Image Viewer

- Added shared full-screen image viewer modal.
- Added Fit / 1:1 / Zoom controls.
- Added click-to-view behavior for Palette Lab previews, generated images, and asset inspector previews.
- Fixed Palette Lab preview mode CSS to avoid squashing images.


## PF-0009.1
- Asset Browser thumbnail images now open the universal viewer directly.
- Card body still selects the asset for inspection.
- Zoom overlay is now visually tied to the clickable thumbnail area.


## PF-0010.1 Asset State Clarity Patch

- Clear Incoming / Accepted asset badges.
- Inspector shows current image path, original image path, accepted copy path, and project root.
- Accepted assets use the accepted copy as their active image.
- Generated assets keep stable default names.
- Character generation is locked to safe square sizes: 512, 768, 1024.

## PF-0012.2

Quick favorite toggle and seed UI cleanup.

## PF-0013 Export Foundation: Godot + Aseprite

- Pixel Factory is intentionally focused on only two external tools: Godot and Aseprite.
- Export foundation is PNG-first: copied image, sidecar JSON, and per-target manifest.
- Export paths live under `PixelFactory-Projects/default/Exports/Godot` and `PixelFactory-Projects/default/Exports/Aseprite`.
- Future export work should build on this foundation rather than adding unrelated external app targets.


## PF-0013.3 — Export Selection Foundation

- Added selected-asset batch export endpoint for Godot/Aseprite.
- Added Asset Browser export checkboxes and inspector selection toggle.
- Added Exporter controls for exporting selected assets and clearing selection.
- Kept PF-0013 export scope PNG-first with JSON sidecars and manifests.

## PF-0014.2 — Tile / Asset Workflow Cleanup

- Kept Tile Studio generation results routed to Tile Studio.
- Added Palette Lab source selection for recent assets.
- Improved Palette Lab preview containment for larger generated assets.
- Added Asset Browser type filter and sort controls.
- Renamed user-facing Incoming language to Candidate language.
- Added cleanup for unsaved candidate assets.
- Made favorites automatically accept/save assets.


## PF-0014.3 — Candidate Cleanup Fix

- Fixed Clear Unsaved Candidates so it deletes unsaved candidate assets from disk and metadata.
- Kept accepted and favorited assets safe during candidate cleanup.
- Clears stale workspace state if the current workspace points to a deleted candidate.
- Documented the PF-0014 generated dark multi-panel UI concept as the global Pixel Factory UI target.


## PF-0017 — Pixel Snap Foundation

- Added first Palette Lab Pixel Snap processing path.
- Added Pixel Size controls for Palette Lab and compare viewer.
- Added Pixel Snap operation modes for preview processing.
- Enabled Pixel Snap cleanup card in Palette Lab.
- This is a local foundation inspired by Sprite Fusion Pixel Snapper; upstream engine integration can be evaluated later.


## PF-0018.1
- Unified Palette Lab layout around the loaded canvas.
- Moved Processing Pipeline and History into the canvas area.
- Removed duplicate sidebar Pixel Size control; Pixel Snap Grid Size now drives snap pixel size.
- Added preview camera controls and compare grid toggle.

## PF-0018.4 - Compare Viewer Control Polish
- Tightened Palette Lab compare viewer controls so the image area stays dominant.
- Added a compact Review Controls label to clarify compare controls are synced with Palette Lab.
- Polished compare toolbar button sizing/alignment.
- Strengthened compare grid overlay layering and on/off visual states.

## PF-0019.3 - Palette Canvas State Polish
- Moved Palette Lab asset/save controls into the left Palette Lab sidebar.
- Reduced top workspace clutter so the canvas becomes the primary work area.
- Auto-updates the processed preview after loading an asset when auto-update is enabled.
- Fixed main canvas 1:1 mode to keep original and processed sides aligned.
- Added clearer Difference On/Off canvas state.

## PF-0019.5 - Palette Lab toolbox/canvas finish
- Moved Repair Toolbox above the Canvas so core controls are always available without scrolling.
- Compacted Repair Toolbox layout for cleaner Photoshop-style workspace flow.
- Added active visual states for Fit and 1:1 canvas controls.
- Improved main Canvas 1:1 sizing/alignment for before/after comparison.
- Tightened Pipeline/History footer spacing and bottom status footer behavior.

## PF-0019.9 - Edge Cleanup Repair Stage
- Added native Edge Cleanup as the next Repair Toolbox feature.
- Added Edge Cleanup tab with On/Off and Edge Strength controls.
- Backend now performs conservative jaggy/stair-step cleanup after Pixel Snap/Palette Normalize.
- Tightened Palette tab layout so Normalize toggle sits beside its tolerance slider.
- Further compacted Repair Toolbox active panels so Canvas keeps priority.
- Updated version/cache to PF-0019.9.

## PF-0024 - Palette Statistics

Added:
- Added Palette Statistics panel to Palette Lab.
- Shows image size, unique colors, transparency, semi-alpha, estimated bits-per-pixel, palette utilization, most-used color, and least-used color.
- Added Copy HEX buttons for most-used and least-used palette colors.

Changed:
- Palette statistics refresh when a source image loads or a processed preview updates.


PF-0030
-------
Added:
• Processing Pipeline Manager panel in Palette Lab.
• Central stage toggles for Smart Downscale, Pixel Snap, Color Cleanup, Palette Normalize, Alpha Cleanup, Orphan Cleanup, Edge Cleanup, and Resize.
• Live stage summary showing how many pipeline stages are enabled.

Changed:
• Version/cache markers updated to PF-0030.

Safety:
• No backend processing changes.
• No Asset Browser changes.

PF-0031
-------
Added:
• Morphology Cleanup repair tab in Palette Lab.
• Morphology Cleanup stage in the Processing Pipeline manager.
• Native backend morphology cleanup pass for isolated specks and tiny transparent pinholes.
• Diagnostics/reporting for morphology cleanup in Cleanup Diagnostics and Pixel Report.

Changed:
• Version/cache markers updated to PF-0031.

Safety:
• Morphology Cleanup is off by default.
• No Asset Browser changes.

PF-0033–PF-0036
----------------
Added:
- Smarter cleanup diagnostics with no-op explanations.
- Cleanup stage guidance so 0 px reads as no repair needed instead of failure.
- Cleanup quality pack covering edge, morphology, jaggy, and palette quantization refinements.

Changed:
- Hid the older lower Pipeline/History strip to reduce Palette Lab clutter.
- Updated app version/cache markers to PF-0036.
- Made edge, morphology, and jaggy cleanup more conservative and easier to trust.
- Improved palette quantization preservation of alpha and transparent pixels.

PF-0037
-------
Added:
- Export Target presets for 16×16 through 2048×2048.
- Target-size nearest-neighbor export mode in Resize tools.
- Resize diagnostics/reporting now shows target output sizes when used.

Changed:
- Updated app version/cache markers to PF-0037.


PF-0038
-------
Added:
- Clarified Resize tools with Output Scale vs Target Resolution language.
- Added helper text explaining exact target exports and smart downscale order.

Changed:
- Updated app version/cache markers to PF-0038.
- Diagnostics/reporting now uses clearer export-size labels.

PF-0039
-------
Added:
- Analysis & Reports hub to group diagnostics, pixel report, metadata, history, and palette statistics.
- Clearer manual-control language for the Processing Pipeline panel.

Changed:
- Updated app version/cache markers to PF-0039.
- Collapsed secondary detail panels by default to reduce lower-page clutter.
- Renamed the pipeline Resize stage label to Export Size for consistency with Output Scale / Target Resolution.

Safety:
- No backend processing changes.
- No Asset Browser changes.


PF-0040
-------
Added:
- Image Analysis panel inside Analysis & Reports.
- Readiness score, detected image traits, recommended cleanup stages, and skip/optional guidance.

Changed:
- Updated app version/cache markers to PF-0040.

Safety:
- Read-only recommendation engine only.
- No backend processing changes.
- No Asset Browser changes.

PF-0041
-------
Added:
- Apply Recommended Pipeline button in Image Analysis.
- Auto Pipeline Preview explaining the safe recommended stage changes.
- Conservative recommendation application for Smart Downscale, Pixel Snap, Palette Normalize, Alpha Cleanup, Edge Cleanup, and Export Size.

Changed:
- Updated app version/cache markers to PF-0041.

Safety:
- Manual controls remain fully available after applying recommendations.
- Morphology, Jaggy, and Orphan Cleanup stay manual by default to avoid over-cleaning detailed sprites.
- No backend processing changes.
- No Asset Browser changes.

PF-0042
-------
Added:
- Safe Auto Pipeline behavior so recommendations do not surprise-change output size.
- Export Size Notice under Output Scale / Target Resolution.
- Export warning inside Image Analysis when Target Resolution will shrink or upscale the asset.
- Suggested / Manual recommendation lane for Smart Downscale, Morphology, Jaggy, and other detail-sensitive stages.

Changed:
- Renamed Readiness Score to Analysis Confidence to avoid implying visual quality judgment.
- Apply Recommended Pipeline is now Apply Safe Pipeline.
- Auto Pipeline no longer toggles Smart Downscale automatically.
- Auto Pipeline never changes Output Scale or Target Resolution.
- Updated version/cache markers to PF-0042.

Safety:
- No backend processing algorithm changes.
- No Asset Browser changes.
- Manual controls remain fully available.

PF-0043
-------
Added:
- Canvas-first Palette Lab layout pass.

Changed:
- Moved Analysis & Reports below the canvas so controls/reporting no longer push the preview down.
- Collapsed report panels by default to reduce clutter.
- Kept Processing Pipeline clearly positioned as advanced manual controls.
- Updated version/cache markers to PF-0043.

Fixed:
- Reduced repeated helper clutter inside pipeline stage toggles.

PF-0044
-------
Added:
- Palette Lab v2 reduction controls.
- Target Count slider synced with Palette Target.
- Quick target chips for Original, 8, 16, 24, 32, 48, 64, 128, and 256 colors.
- Palette Preview summary showing source colors to processed colors, colors removed, reduction percent, target, and transparency safety.
- Top Visible Colors swatch strip with click-to-copy HEX support.
- Preserve Transparency toggle inside the Palette pane, synced with the canvas transparency control.

Changed:
- Palette Statistics now compares source and processed palette state instead of only showing a single static scan.
- Updated app version/cache markers to PF-0044.

Fixed:
- Reduced horizontal overflow in the left Repair Toolbox.
- Wrapped export warning/help text so it no longer gets cut off in the compact canvas-first layout.

Safety:
- No new workflow presets.
- No Asset Browser changes.
- Backend processing remains compatible with the existing /api/process path.
