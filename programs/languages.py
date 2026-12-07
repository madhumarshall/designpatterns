from __future__ import annotations

from programs.java_catalog import JAVA_PROGRAMS
from programs.python_catalog import PYTHON_PROGRAMS


LANGUAGE_LABELS = {"java": "Java", "python": "Python"}
LANGUAGE_PROGRAMS = {"java": JAVA_PROGRAMS, "python": PYTHON_PROGRAMS}
LANGUAGE_EXTENSIONS = {"java": "java", "python": "py"}


def program(language: str, pattern_id: str) -> str:
    try:
        return LANGUAGE_PROGRAMS[language][pattern_id]
    except KeyError as exc:
        raise ValueError(f"No {language} program for pattern {pattern_id!r}") from exc
