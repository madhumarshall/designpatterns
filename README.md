# Design Patterns Manual Explorer

A self-contained Java/Python learning application for all 23 classic GoF design patterns. It provides terminal and browser interfaces with no third-party Python packages.

## Start

Run the terminal explorer:

```bash
python C:\Agents\DesignPatterns\runManually.py
```

Git Bash:

```bash
python /c/Agents/DesignPatterns/runManually.py
```

Ubuntu/WSL:

```bash
python3 /mnt/c/Agents/DesignPatterns/runManually.py
cd /mnt/c/Agents/DesignPatterns
./runManually.py
./runManuallyUi.sh
# Permission-safe fallback:
bash ./runManuallyUi.sh
```

Run the local browser UI (the displayed examples are never executed):

```powershell
python runManuallyUi.py
```

Git Bash/WSL:

```bash
./runManuallyUi.sh
# or explicitly:
python3 runManuallyUi.py
```

Open `http://127.0.0.1:8000/`. Use `--host` or `--port` when a different endpoint is needed. The page includes grouped search/filter, details for all Java and Python programs, copy buttons, Back/Home, and a server quit action.

## Latest Updates

Choose **Latest Updates** in either launcher, click it in the browser header, or run:

```bash
python runManually.py --latest
```

The standard-library-only checker reads at most three official/current sources:
Python What's New, Oracle's Java SE language documentation, and the official
`iluwatar/java-design-patterns` release-history page. Results include a checked-at UTC
time, online/fallback labels, what changed, why it matters, and a next learning
step. Network or TLS failure uses previously cached metadata, then local source
metadata. It never infers a release or feature that the source did not state.
Successful metadata is cached locally in `data/latest_updates_cache.json`
(ignored by Git).

## Navigation

1. Choose Java or Python.
2. Choose a category:
   - Creational (5)
   - Structural (7)
   - Behavioral (11)
3. Choose a pattern.
4. Choose:
   - Understand the pattern and use cases
   - View complete program
   - Live execute line-by-line

Every menu has Back and Exit.

## Pattern fundamentals

Each fundamentals view explains:

- Intent
- Problem being solved
- Roles/participants
- Collaboration flow
- Practical use cases
- Tradeoffs

## Complete programs

Every pattern has a complete Java and Python program. Use the menu to view and study one, or print/save it directly:

```bash
python runManually.py --language java --pattern singleton --show-program
python runManually.py --language python --pattern observer --show-program
python runManually.py --language java --pattern builder --show-program --save-program C:\temp\Builder.java
```

## Live debugging

Python live mode uses `sys.settrace` to show calls, line execution, repeated loop lines, locals, stack, returns, and stdout. Java mode compiles with `javac -g`, discovers source breakpoints with `javap`, and drives `jdb` to show source lines, methods, stack, locals, and program output.

Use a paced mode:

```bash
python runManually.py --language python --pattern observer --live --live-delay 0.8
python runManually.py --language java --pattern command --live --live-manual
```

Without JDB, Java still runs normally and reports that line-level debugging is unavailable.

## Utility commands

```bash
python runManually.py --list --language java
python runManually.py --list --language python
python runManually.py --doctor
```

## Requirements and portability

- Python 3.10+ to run the explorer.
- Java/JDK with `java` and `javac` for Java program execution.
- `jdb` and `javap` for Java line-level debugging.
- No pip/npm packages are required.
- Paths and tools are detected at runtime; examples can also be saved to any user-writable location.

## Modular layout

- `runManually.py`: menu and presentation layer.
- `runManuallyUi.py`: dependency-free local HTTP server and browser UI.
- `runManuallyUi.sh`: executable Unix entry point that always invokes Python.
- `catalog.py`: catalog loading/validation.
- `data/patterns.json`: grouped metadata and use cases.
- `programs/java_catalog.py`: Java complete examples.
- `programs/python_catalog.py`: Python complete examples.
- `programs/languages.py`: language routing.
- `live_debugger.py`: Python/JDB live instrumentation.
- `tests/test_app.py`: catalog, compilation, runtime, terminal, and local HTTP UI tests.

## Tests

```bash
python -m unittest discover -s tests -v
```
