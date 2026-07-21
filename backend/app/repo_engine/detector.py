"""
CodeLens - Language Detector
Detects programming languages in a repository via file extensions
and content heuristics.
"""

import mmap
import os
from collections import Counter
from pathlib import Path
from typing import Dict, List, Optional, Set


# ---------------------------------------------------------------------------
# Language mapping: extension -> language name
# ---------------------------------------------------------------------------
EXTENSION_MAP: Dict[str, str] = {
    # Python
    ".py": "Python",
    ".pyw": "Python",
    ".pyi": "Python",
    # JavaScript / TypeScript
    ".js": "JavaScript",
    ".jsx": "JavaScript",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".mjs": "JavaScript",
    ".cjs": "JavaScript",
    # Java
    ".java": "Java",
    # C-family
    ".c": "C",
    ".h": "C",
    ".cpp": "C++",
    ".hpp": "C++",
    ".cc": "C++",
    ".cxx": "C++",
    ".go": "Go",
    ".rs": "Rust",
    ".swift": "Swift",
    ".kt": "Kotlin",
    ".kts": "Kotlin",
    # Web
    ".html": "HTML",
    ".htm": "HTML",
    ".css": "CSS",
    ".scss": "SCSS",
    ".sass": "Sass",
    ".less": "Less",
    # Data / Config
    ".json": "JSON",
    ".yaml": "YAML",
    ".yml": "YAML",
    ".toml": "TOML",
    ".xml": "XML",
    ".sql": "SQL",
    # Shell / Scripts
    ".sh": "Shell",
    ".bash": "Shell",
    ".zsh": "Shell",
    ".fish": "Shell",
    ".ps1": "PowerShell",
    ".bat": "Batch",
    ".cmd": "Batch",
    # Other
    ".rb": "Ruby",
    ".php": "PHP",
    ".r": "R",
    ".pl": "Perl",
    ".lua": "Lua",
    ".scala": "Scala",
    ".clj": "Clojure",
    ".ex": "Elixir",
    ".exs": "Elixir",
    ".erl": "Erlang",
    ".hs": "Haskell",
    ".ml": "OCaml",
    ".fs": "F#",
    ".dart": "Dart",
    ".jl": "Julia",
    ".nim": "Nim",
    ".zig": "Zig",
    ".v": "V",
    ".odin": "Odin",
    ".crystal": "Crystal",
    ".cr": "Crystal",
    ".groovy": "Groovy",
    ".tf": "HCL",
    ".hcl": "HCL",
    ".dockerfile": "Dockerfile",
    ".makefile": "Makefile",
    ".cmake": "CMake",
}

# ---------------------------------------------------------------------------
# Shebang patterns
# ---------------------------------------------------------------------------
SHEBANG_PATTERNS: Dict[str, str] = {
    "python": "Python",
    "python3": "Python",
    "node": "JavaScript",
    "bash": "Shell",
    "sh": "Shell",
    "zsh": "Shell",
    "ruby": "Ruby",
    "perl": "Perl",
    "php": "PHP",
    "lua": "Lua",
    "rscript": "R",
}

# ---------------------------------------------------------------------------
# Ignore patterns
# ---------------------------------------------------------------------------
IGNORE_DIRS: Set[str] = {
    ".git",
    ".github",
    ".gitignore",
    "node_modules",
    "vendor",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".venv",
    "venv",
    "env",
    "dist",
    "build",
    "target",
    ".idea",
    ".vscode",
    "coverage",
    ".coverage",
    "htmlcov",
    ".tox",
    ".egg-info",
    "site-packages",
    "eggs",
    "lib",
    "lib64",
    "parts",
    "sdist",
    "wheels",
    "pip-wheel-metadata",
    "share",
    "var",
}

IGNORE_EXTENSIONS: Set[str] = {
    ".min.js",
    ".min.css",
    ".map",
    ".lock",
    ".sum",
    ".mod",
}


class LanguageDetector:
    """Detects programming languages in a repository.

    Produces statistics suitable for the AI layer and UI display.
    """

    def __init__(self, repo_path: str) -> None:
        self._repo_path = Path(repo_path)
        self._stats: Dict[str, int] = {}
        self._total_files: int = 0
        self._total_lines: int = 0

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def detect(self) -> Dict[str, any]:
        """Run full language detection on the repository.

        Returns:
            Dict with language stats, file counts, and line counts.
            {
                "languages": {"Python": 45, "JavaScript": 12, ...},
                "total_files": 57,
                "total_lines": 3420,
                "primary_language": "Python",
            }
        """
        language_counter: Counter = Counter()
        total_lines = 0
        file_count = 0

        for file_path in self._walk_source_files():
            file_count += 1
            lang = self._detect_file_language(file_path)
            if lang:
                language_counter[lang] += 1

            lines = self._count_lines(file_path)
            total_lines += lines

        self._stats = dict(language_counter)
        self._total_files = file_count
        self._total_lines = total_lines

        primary = self._stats.most_common(1)[0][0] if self._stats else "Unknown"

        return {
            "languages": self._stats,
            "total_files": self._total_files,
            "total_lines": self._total_lines,
            "primary_language": primary,
        }

    # ------------------------------------------------------------------
    # Private Helpers
    # ------------------------------------------------------------------
    def _walk_source_files(self):
        """Yield source file paths, skipping ignored directories."""
        for root, dirs, files in os.walk(self._repo_path):
            # Skip ignored directories in-place
            dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]

            for filename in files:
                file_path = Path(root) / filename

                # Skip hidden files
                if filename.startswith("."):
                    continue

                # Skip ignored extensions
                if any(str(file_path).endswith(ext) for ext in IGNORE_EXTENSIONS):
                    continue

                # Skip binary files
                if self._is_binary(file_path):
                    continue

                yield file_path

    def _detect_file_language(self, file_path: Path) -> Optional[str]:
        """Detect language for a single file.

        Strategy:
        1. Extension mapping (fastest).
        2. Filename matching (Dockerfile, Makefile, etc.).
        3. Shebang detection (for extensionless scripts).
        """
        # 1. Extension
        ext = file_path.suffix.lower()
        if ext in EXTENSION_MAP:
            return EXTENSION_MAP[ext]

        # 2. Filename (case-insensitive)
        name_lower = file_path.name.lower()
        if name_lower == "dockerfile":
            return "Dockerfile"
        if name_lower in ("makefile", "gnumakefile"):
            return "Makefile"
        if name_lower == "cmakelists.txt":
            return "CMake"

        # 3. Shebang (for scripts without extension)
        if file_path.stat().st_size > 0:
            return self._detect_shebang(file_path)

        return None

    def _detect_shebang(self, file_path: Path) -> Optional[str]:
        """Read first line and detect interpreter from shebang."""
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                first_line = f.readline(256).strip()
        except (OSError, UnicodeDecodeError):
            return None

        if not first_line.startswith("#!"):
            return None

        # Parse shebang: #!/usr/bin/env python3
        parts = first_line.replace("#!/usr/bin/env ", "").replace("#!/usr/bin/", "").split()
        if not parts:
            return None

        interpreter = parts[0].lower()
        for pattern, lang in SHEBANG_PATTERNS.items():
            if pattern in interpreter:
                return lang

        return None

    def _count_lines(self, file_path: Path) -> int:
        """Count lines in a file efficiently."""
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                return sum(1 for _ in f)
        except (OSError, UnicodeDecodeError):
            return 0

    def _is_binary(self, file_path: Path) -> bool:
        """Check if a file is binary using null-byte heuristic.

        Reads first 8KB and checks for null bytes or high ratio
        of non-printable characters.
        """
        try:
            with open(file_path, "rb") as f:
                chunk = f.read(8192)
                if not chunk:
                    return False
                if b"\x00" in chunk:
                    return True
                # High ratio of non-printable chars suggests binary
                non_printable = sum(1 for b in chunk if b < 32 and b not in (9, 10, 13))
                return non_printable / len(chunk) > 0.3
        except OSError:
            return True
