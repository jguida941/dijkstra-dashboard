# Dijkstra Path Visualizer

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://python.org)
[![PyQt6](https://img.shields.io/badge/PyQt6-GUI-green.svg)](https://pypi.org/project/PyQt6/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Dijkstra](https://img.shields.io/badge/Algorithm-Dijkstra-orange.svg)](https://en.wikipedia.org/wiki/Dijkstra%27s_algorithm)
[![BFS](https://img.shields.io/badge/Algorithm-BFS-blueviolet.svg)](https://en.wikipedia.org/wiki/Breadth-first_search)
[![Bellman-Ford](https://img.shields.io/badge/Algorithm-Bellman--Ford-ff69b4.svg)](https://en.wikipedia.org/wiki/Bellman%E2%80%93Ford_algorithm)
[![A*](https://img.shields.io/badge/Algorithm-A%2A-teal.svg)](https://en.wikipedia.org/wiki/A*_search_algorithm)
![Platform](https://img.shields.io/badge/Platform-macOS%20%7C%20Windows%20%7C%20Linux-red.svg)
![Graph Theory](https://img.shields.io/badge/Graph_Theory-Shortest_Path-purple.svg)

Build a weighted graph and watch Dijkstra, BFS, Bellman–Ford, or A* find a path through it. Step forward or backward, or drag the timeline to see how the distance table, highlighted pseudocode, and narration change with each decision.

## Demo

![Dijkstra playing in Neon Dark with live distances and highlighted pseudocode, followed by timeline scrubbing, Theme Studio, BFS, a layout change, and the Classroom theme](img/visualizer-walkthrough.gif)

## Quick start

From the repository folder, run the launcher with **Python 3.10+**. It creates a local `.venv`, installs PyQt6 and the app on first use, and reuses that environment on later runs.

| Platform | Launch |
| --- | --- |
| macOS or Linux | `python3 launch.py` |
| Windows | `py launch.py` |

On macOS, you can also double-click `launch.command` in Finder. It keeps Terminal open if startup fails.

**Try the demo graph.** Set the start to **A** and the target to **E**. Choose **Dijkstra** and click **Run** to see A → C → E, with total weight 8. Switch to **BFS** and run again. It takes the direct A → E edge in one hop.

### Manual installation and tests

To manage the environment yourself, create one with `python -m venv .venv`. Activate it with `source .venv/bin/activate` on macOS or Linux, or `.venv\Scripts\Activate.ps1` in Windows PowerShell.

```sh
python -m pip install -e ".[dev]"
pytest
```

For a runtime-only install, use `python -m pip install -e .`. The installed app runs as `dijkstra-ui` or `python -m dijkstra_dashboard`. From a source checkout you can also install [requirements.txt](requirements.txt) with `python -m pip install -r requirements.txt` and run `python main.py`. PyQt6 6.4 or later is the only runtime dependency.

## Screenshots

| Neon Dark | Algorithm Inspector |
| :---: | :---: |
| [![Visualizer in the Neon Dark theme](img/theme-neon.png)](img/theme-neon.png) | [![Algorithm Inspector mid-run with the distance table, highlighted pseudocode, and narration](img/inspector-midrun.png)](img/inspector-midrun.png) |

| Midnight | Paper Light |
| :---: | :---: |
| [![Visualizer in the Midnight theme](img/theme-midnight.png)](img/theme-midnight.png) | [![Visualizer in the colorblind-safe Paper Light theme](img/theme-paper.png)](img/theme-paper.png) |

## Documentation

- [Using the visualizer](docs/usage.md): covers playback, the inspector, editing shortcuts, graph generation, layouts, JSON files, PNG/SVG export, and Theme Studio.
- [Algorithms and architecture](docs/algorithms-and-architecture.md): explains how each algorithm chooses a path and how the app turns its steps into a replayable visualization.
- [Contributing](.github/CONTRIBUTING.md): get maintainer approval on the issue before starting a patch.

## License

Released under the [MIT License](LICENSE). Copyright (c) 2025 Justin Guida.
