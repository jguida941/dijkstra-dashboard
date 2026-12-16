# Using the visualizer

The app opens the six-node A–F demo graph. Choose a start, target, and algorithm in the controls panel. Select **Run** to play from the beginning or **Step** to inspect the first event. To restore this graph after editing, choose **Graph → New Demo Graph**.

## Playback and inspector

| Action | Control |
| --- | --- |
| Pause or resume | **Play/Pause** or Space |
| Step back or forward | **Back** / **Step** or Left / Right arrow |
| Jump to the first or last step | Home / End |
| Jump to any step | Drag the timeline scrubber |
| Change autoplay speed | Adjust the speed slider |
| Clear the run and its highlights | **Reset** |

The distance table and highlighted pseudocode line follow the selected step, including when you scrub backwards. The narration records visits, relaxations, skipped edges, and whether the target was found or unreachable. The legend distinguishes the current node, visited nodes, the final path, and nodes outside the path or unreachable from the start.

At the end of a run, the inspector summarizes the path, cost, visits, relaxations, skips, and comparisons. Run another algorithm with the same start and target to see the results compared. [How the algorithms choose a path](algorithms-and-architecture.md#algorithms).

When a combo box, slider, or text field has focus, it receives your keystrokes. Click the canvas to use playback shortcuts again. Drag the splitters between the controls, canvas, and inspector to resize the panels.

## Graph editing and controls

The **Help → Controls** dialog also lists editing gestures and shortcuts.

| Action | Input |
| --- | --- |
| Add a node | Shift-click empty canvas |
| Add or update a weighted edge | Hold Ctrl, Option, or Shift and click two nodes, then enter the weight |
| Rename a node | Double-click it |
| Edit an edge weight | Double-click the edge or its weight chip |
| Move a node | Drag it |
| Move a group | Cmd-click nodes to select them, then drag any selected node |
| Remove a node or edge | Select it and press Delete or Backspace |
| Pan | Drag empty canvas, right-drag, or middle-drag |
| Zoom or fit | Scroll at the cursor, use the +/− and 100% overlay buttons, or choose a zoom action under **View** |
| Undo or redo an edit | **Edit → Undo / Redo** or Ctrl+Z / Ctrl+Shift+Z (Cmd on macOS) |

Turn on **Directed** to draw an edge from the first node you select to the second. Add a reverse edge for two-way travel with different weights. Undo and redo cover adding, deleting, renaming, changing weights, moving nodes, applying layouts, and toggling direction. One drag counts as one edit.

Long edge weights appear with **≈** and up to four significant digits. Hover over the weight or its edge to read the full stored value, even before running a search. Double-click the weight to edit it.

When nodes overlap, the canvas can show them apart so you can select them individually. Hover over a displaced node to see the explanation. Opening a graph, zooming and fitting leave the coordinates used for search and saving unchanged. Dragging a node moves it to the drop position. In a crowded graph, you may still need to move nodes to make room for every label.

## Graph files, layouts, and export

| Task | Where to go |
| --- | --- |
| Start a graph | **Graph → New**, **New Demo Graph**, or **Examples**. The [bundled examples](../examples/) are available in a source checkout. |
| Open or save | **File → Open Graph / Save Graph / Save Graph As**. JSON preserves positions, labels, weights, and directed mode. The recent-files menu keeps the last eight graphs opened or saved. |
| Generate a graph | **Graph → Generate Random…**. Choose 2–50 nodes, edge density, weight range, direction, and whether the graph must be connected. Reuse the displayed seed with the same settings to reproduce it. |
| Arrange nodes | **Graph → Layout** offers Circle, Grid, and Spring. Each layout is deterministic and animates nodes into place. |
| Align nodes | **Graph → Snap to Grid** draws the grid and snaps nodes. Change the spacing with **Grid Size…**. |
| Export the canvas | **File → Export as PNG…** saves a 2× raster image. **Export as SVG…** saves a vector drawing. |

## Themes and Theme Studio

Choose **View → Theme** to switch between Neon Dark, Midnight, Paper Light, and Classroom. The app remembers your choice. Paper Light uses the Okabe–Ito colorblind-safe palette. At the end of a run, Classroom shows the chosen path in green, rejected edges and nodes in red, and unreachable elements in darker brick red.

Open **View → Edit Theme…** to customize the canvas, node and edge states, borders, corner radii, padding, sliders, scrollbars, and splitter handles. Animation options include the relaxation effect, final reveal, motion scale, travel and impact colors, and ring or badge flashes.

Theme Studio can save a custom theme, import or export theme JSON, paste JSON, and copy generated Qt stylesheets (QSS). Import or paste QSS to keep it as a stylesheet layer. Choose **Import pasted QSS** to copy its colors into the editable fields. Subsequent manual color edits take precedence when you save. Delete saved themes inside the editor or through **View → Delete Custom Theme…**.

[Quick start and screenshots](../README.md) · [Algorithms and architecture](algorithms-and-architecture.md)
