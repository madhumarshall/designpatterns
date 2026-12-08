#!/usr/bin/env python3
"""Manual Java/Python Design Patterns explorer with complete code and paced live tracing."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from catalog import CatalogError, PatternCatalog
from latest_updates import check_latest_updates, format_latest_updates
from live_debugger import run_java, run_python
from programs.languages import LANGUAGE_LABELS, LANGUAGE_PROGRAMS, program

BACK = "__back__"
EXIT = "__exit__"
COLORS = {
    "reset": "\033[0m", "bold": "\033[1m", "dim": "\033[2m",
    "cyan": "\033[96m", "blue": "\033[94m", "green": "\033[92m",
    "yellow": "\033[93m", "red": "\033[91m", "magenta": "\033[95m",
}
USE_COLOR = bool(
    sys.stdout.isatty() and "NO_COLOR" not in os.environ
    and os.environ.get("TERM") != "dumb"
)


def paint(text: str, *styles: str) -> str:
    if not USE_COLOR:
        return text
    return "".join(COLORS.get(style, "") for style in styles) + text + COLORS["reset"]


def heading(title: str) -> None:
    rule = "=" * min(92, max(50, len(title) + 8))
    print("\n" + paint(rule, "cyan", "dim"))
    print(paint(title, "cyan", "bold"))
    print(paint(rule, "cyan", "dim"))


def menu(title: str, choices: list[tuple[str, Any]], *, back: bool = True) -> Any:
    heading(title)
    for index, (label, _) in enumerate(choices, 1):
        print(f"{paint(str(index), 'green', 'bold')}. {label}")
    if back:
        print(f"{paint('B', 'yellow', 'bold')}. Back")
    print(f"{paint('0', 'red', 'bold')}. Exit")
    while True:
        try:
            selected = input(paint("Select: ", "bold")).strip()
        except (EOFError, KeyboardInterrupt):
            return EXIT
        if selected == "0":
            return EXIT
        if back and selected.lower() in {"b", "back"}:
            return BACK
        if selected.isdigit() and 1 <= int(selected) <= len(choices):
            return choices[int(selected) - 1][1]
        print(paint("Enter a listed number, B, or 0.", "yellow"))


def line_numbered(source: str) -> str:
    return "\n".join(
        f"{line_number:>4} | {line}"
        for line_number, line in enumerate(source.splitlines(), 1)
    )


class DesignPatternsApp:
    def __init__(self) -> None:
        self.catalog = PatternCatalog()
        for language in LANGUAGE_LABELS:
            self.catalog.validate_program_keys(set(LANGUAGE_PROGRAMS[language]))

    def fundamentals(self, pattern: dict[str, Any]) -> None:
        heading(f"{pattern['name']} fundamentals")
        print(paint("Group", "magenta", "bold") + f": {pattern['group']}")
        print(paint("Intent", "magenta", "bold") + f": {pattern['intent']}")
        print(paint("Problem solved", "magenta", "bold") + f": {pattern['problem']}")
        print(paint("Roles", "cyan", "bold") + ":")
        for role in pattern["roles"]:
            print("  - " + role)
        print(paint("How it works", "cyan", "bold") + f": {pattern['flow']}")
        print(paint("Use cases", "green", "bold") + ":")
        for use_case in pattern["useCases"]:
            print("  - " + use_case)
        print(paint("Tradeoffs", "yellow", "bold") + ":")
        for tradeoff in pattern["tradeoffs"]:
            print("  - " + tradeoff)

    def complete_program(
        self,
        pattern: dict[str, Any],
        language: str,
        save_to: Path | None = None,
    ) -> None:
        source = program(language, pattern["id"])
        heading(f"Complete {LANGUAGE_LABELS[language]} program: {pattern['name']}")
        self.fundamentals(pattern)
        print(paint("\nFULL PROGRAM", "cyan", "bold"))
        print(line_numbered(source))
        if save_to:
            save_to.parent.mkdir(parents=True, exist_ok=True)
            save_to.write_text(source, encoding="utf-8")
            print(paint(f"\nSaved to: {save_to}", "green"))

    def show_live_event(self, event: dict[str, Any]) -> None:
        if USE_COLOR and sys.stdout.isatty():
            sys.stdout.write("\033[2J\033[H")
        heading(f"Live step {event['step']}: {event['kind'].upper()}")
        print(paint("Function", "cyan", "bold") + f": {event.get('function', '')}")
        print(paint("Line", "cyan", "bold") + f": {event.get('line', '')}")
        print(paint("Source", "magenta", "bold") + f": {event.get('source', '')}")
        print(paint("Call stack", "blue", "bold") + ":")
        for frame in event.get("stack", []):
            print("  " + frame)
        print(paint("Live data / locals", "green", "bold") + ":")
        values = event.get("locals", {})
        if not values:
            print("  (none visible yet)")
        for key, value in values.items():
            print(f"  {key:<18} = {value}")
        if event.get("return"):
            print(paint("Return value", "green", "bold") + f": {event['return']}")

    def live_program(
        self,
        pattern: dict[str, Any],
        language: str,
        *,
        delay: float,
        manual: bool,
        raw: bool = False,
    ) -> dict[str, Any]:
        source = program(language, pattern["id"])
        auto = not manual
        visible = True
        event_count = 0

        def callback(event: dict[str, Any]) -> None:
            nonlocal auto, visible, event_count
            if not visible:
                return
            event_count += 1
            self.show_live_event(event)
            if not auto:
                try:
                    choice = input(
                        paint("Enter=next  A=auto  0=hide remaining steps: ", "bold")
                    ).strip().lower()
                except (EOFError, KeyboardInterrupt):
                    choice = "a"
                if choice == "a":
                    auto = True
                if choice == "0":
                    visible = False
            elif delay:
                time.sleep(delay)

        heading(f"Live {LANGUAGE_LABELS[language]} pattern execution: {pattern['name']}")
        print(f"Intent: {pattern['intent']}")
        print("Tracing functions, line events, loops, locals, call stack, and program output.")
        if language == "python":
            result = run_python(source, callback=callback)
        else:
            print(paint("Launching javac + JDB...", "yellow"))
            result = run_java(source, callback=callback)
        heading("Live execution result")
        print(paint("Success", "green" if result.get("ok") else "red", "bold")
              + f": {result.get('ok', False)}")
        print(paint("Tool", "cyan", "bold") + f": {result.get('tool', '')}")
        print(paint("Events", "cyan", "bold") + f": {len(result.get('events', []))}")
        if result.get("program_output"):
            print(paint("\nPROGRAM OUTPUT", "green", "bold"))
            print(result["program_output"])
        elif result.get("output") and (language == "python" or raw or not result.get("ok")):
            print(paint("\nPROGRAM / DEBUGGER OUTPUT", "green", "bold"))
            print(result["output"])
        if result.get("error"):
            print(paint("\nTOOL DIAGNOSTIC", "red", "bold"))
            print(result["error"])
        return result

    def pause(self) -> str:
        try:
            selected = input(paint("\nEnter=continue  B=back  0=exit: ", "bold")).strip()
        except (EOFError, KeyboardInterrupt):
            return EXIT
        if selected == "0":
            return EXIT
        if selected.lower() in {"b", "back"}:
            return BACK
        return BACK

    def pattern_menu(self, pattern: dict[str, Any], language: str) -> str:
        while True:
            selected = menu(
                f"{pattern['name']} [{LANGUAGE_LABELS[language]}]",
                [
                    ("Understand the pattern and use cases", "fundamentals"),
                    ("View complete program", "program"),
                    ("Live execute line-by-line", "live"),
                ],
            )
            if selected in {BACK, EXIT}:
                return str(selected)
            if selected == "fundamentals":
                self.fundamentals(pattern)
                if self.pause() == EXIT:
                    return EXIT
            elif selected == "program":
                self.complete_program(pattern, language)
                if self.pause() == EXIT:
                    return EXIT
            elif selected == "live":
                speed = menu(
                    "Live instruction speed",
                    [
                        ("One line at a time - press Enter", "manual"),
                        ("Slow - 0.8 seconds per instruction", 0.8),
                        ("Medium - 0.35 seconds per instruction", 0.35),
                        ("Fast - no delay", 0.0),
                    ],
                )
                if speed == EXIT:
                    return EXIT
                if speed == BACK:
                    continue
                self.live_program(
                    pattern, language,
                    delay=0.0 if speed == "manual" else float(speed),
                    manual=speed == "manual",
                )
                if self.pause() == EXIT:
                    return EXIT

    def group_menu(self, group: dict[str, Any], language: str) -> str:
        while True:
            selected = menu(
                f"{LANGUAGE_LABELS[language]} / {group['name']} ({len(group['items'])} patterns)",
                [
                    (pattern["name"], pattern)
                    for pattern in group["items"]
                ],
            )
            if selected == BACK or selected == EXIT:
                return str(selected)
            result = self.pattern_menu({**selected, "group": group["name"]}, language)
            if result == EXIT:
                return EXIT

    def language_menu(self, language: str) -> str:
        while True:
            group = menu(
                f"{LANGUAGE_LABELS[language]} Design Patterns",
                [
                    (f"{item['name']} ({len(item['items'])}) - {item['summary']}", item)
                    for item in self.catalog.groups
                ],
            )
            if group == BACK or group == EXIT:
                return str(group)
            result = self.group_menu(group, language)
            if result == EXIT:
                return EXIT

    def run(self) -> int:
        while True:
            language = menu(
                "Design Patterns - choose language",
                [
                    ("Latest Updates - official docs and release notes", "latest"),
                    ("Java (23 complete programs)", "java"),
                    ("Python (23 complete programs)", "python"),
                ],
                back=False,
            )
            if language == EXIT:
                return 0
            if language == "latest":
                print(format_latest_updates(check_latest_updates()))
                input("\nEnter to return to the menu: ")
                continue
            if self.language_menu(str(language)) == EXIT:
                return 0

    def list_patterns(self, language: str) -> None:
        heading(f"All {LANGUAGE_LABELS[language]} design pattern programs")
        for group in self.catalog.groups:
            print(paint(f"\n[{group['name']}]", "cyan", "bold"))
            for pattern in group["items"]:
                print(f"  {pattern['id']:<24} {pattern['name']:<24} use cases: {', '.join(pattern['useCases'])}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--language", choices=sorted(LANGUAGE_LABELS), default="java")
    parser.add_argument("--pattern", help="Pattern ID, for direct use.")
    parser.add_argument("--list", action="store_true", help="List every pattern.")
    parser.add_argument("--show-program", action="store_true", help="Print the selected language program.")
    parser.add_argument("--save-program", type=Path, help="Save the selected program.")
    parser.add_argument("--live", action="store_true", help="Run the selected program with live tracing.")
    parser.add_argument("--live-delay", type=float, default=0.75)
    parser.add_argument("--live-manual", action="store_true")
    parser.add_argument("--raw-debug", action="store_true")
    parser.add_argument("--doctor", action="store_true", help="Show local runtime/tool availability.")
    parser.add_argument("--latest", action="store_true",
                        help="Check a bounded set of official updates with cache fallback.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        app = DesignPatternsApp()
    except CatalogError as exc:
        print(paint(f"Catalog error: {exc}", "red"), file=sys.stderr)
        return 2
    if args.doctor:
        print(json.dumps({
            "python": sys.version.split()[0],
            "java": shutil.which("java"),
            "javac": shutil.which("javac"),
            "jdb": shutil.which("jdb"),
            "groups": len(app.catalog.groups),
            "patterns": len(app.catalog.patterns),
            "languages": sorted(LANGUAGE_LABELS),
        }, indent=2))
        return 0
    if args.latest:
        print(format_latest_updates(check_latest_updates()))
        return 0
    if args.list:
        app.list_patterns(args.language)
        return 0
    if args.pattern:
        pattern = app.catalog.by_id.get(args.pattern)
        if not pattern:
            print(paint(f"Unknown pattern: {args.pattern}", "red"), file=sys.stderr)
            return 2
        if args.show_program or args.save_program:
            app.complete_program(pattern, args.language, args.save_program)
            return 0
        if args.live:
            result = app.live_program(
                pattern, args.language,
                delay=max(0.0, args.live_delay),
                manual=args.live_manual,
                raw=args.raw_debug,
            )
            return 0 if result.get("ok") else 3
    if args.show_program or args.save_program or args.live:
        print(paint("--show-program, --save-program, and --live require --pattern.", "red"),
              file=sys.stderr)
        return 2
    return app.run()


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        print("\nGoodbye.")
        raise SystemExit(130)
