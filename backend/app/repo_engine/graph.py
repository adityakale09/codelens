"""
CodeLens - Dependency Graph Builder
Constructs module-level dependency graphs from import statements.
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple
from collections import defaultdict

import networkx as nx


# ---------------------------------------------------------------------------
# Data Structures
# ---------------------------------------------------------------------------
@dataclass
class ModuleNode:
    """Represents a module/file in the dependency graph."""
    path: str
    language: str
    symbols: List[str] = field(default_factory=list)
    imports: List[str] = field(default_factory=list)


@dataclass
class DependencyGraph:
    """Structured dependency graph result."""
    nodes: List[Dict] = field(default_factory=list)
    edges: List[Dict] = field(default_factory=list)
    cycles: List[List[str]] = field(default_factory=list)
    entry_points: List[str] = field(default_factory=list)
    isolated_modules: List[str] = field(default_factory=list)
    centrality: Dict[str, float] = field(default_factory=dict)


# ---------------------------------------------------------------------------
# Graph Builder
# ---------------------------------------------------------------------------
class DependencyGraphBuilder:
    """Builds a module-level dependency graph from parsed source files.

    Uses NetworkX for graph algorithms (cycles, centrality, paths).
    """

    def __init__(self, repo_path: str) -> None:
        self._repo_path = Path(repo_path).resolve()
        self._graph = nx.DiGraph()
        self._modules: Dict[str, ModuleNode] = {}

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def add_module(
        self,
        file_path: str,
        language: str,
        symbols: List[str],
        imports: List[str],
    ) -> None:
        """Add a parsed module to the graph.

        Args:
            file_path: Absolute or relative path to source file.
            language: Detected language.
            symbols: Exported symbol names.
            imports: Import paths/strings from parser.
        """
        rel_path = self._normalize_path(file_path)
        node = ModuleNode(
            path=rel_path,
            language=language,
            symbols=symbols,
            imports=imports,
        )
        self._modules[rel_path] = node
        self._graph.add_node(rel_path, language=language, symbols=symbols)

    def build(self) -> DependencyGraph:
        """Build the complete dependency graph.

        Resolves imports to file paths, detects cycles, and calculates
        centrality metrics.

        Returns:
            DependencyGraph with nodes, edges, cycles, and metrics.
        """
        # Resolve all imports to edges
        for module_path, module in self._modules.items():
            for import_str in module.imports:
                target = self._resolve_import(module_path, import_str, module.language)
                if target and target in self._modules:
                    self._graph.add_edge(module_path, target, **{"import": import_str})

        # Detect cycles
        cycles = list(nx.simple_cycles(self._graph))

        # Find entry points (nodes with no incoming edges)
        entry_points = [
            node for node in self._graph.nodes()
            if self._graph.in_degree(node) == 0
        ]

        # Find isolated modules (no edges at all)
        isolated = [
            node for node in self._graph.nodes()
            if self._graph.degree(node) == 0
        ]

        # Calculate betweenness centrality (most important modules)
        try:
            centrality = nx.betweenness_centrality(self._graph)
        except Exception:
            centrality = {}

        # Build result
        nodes = [
            {
                "path": path,
                "language": data.get("language", "Unknown"),
                "symbols": data.get("symbols", []),
                "in_degree": self._graph.in_degree(path),
                "out_degree": self._graph.out_degree(path),
            }
            for path, data in self._graph.nodes(data=True)
        ]

        edges = [
            {
                "source": u,
                "target": v,
                "import": data.get("import", ""),
            }
            for u, v, data in self._graph.edges(data=True)
        ]

        return DependencyGraph(
            nodes=nodes,
            edges=edges,
            cycles=cycles,
            entry_points=entry_points,
            isolated_modules=isolated,
            centrality=centrality,
        )

    # ------------------------------------------------------------------
    # Private Helpers
    # ------------------------------------------------------------------
    def _normalize_path(self, file_path: str) -> str:
        """Convert to relative path from repo root."""
        path = Path(file_path).resolve()
        try:
            return str(path.relative_to(self._repo_path))
        except ValueError:
            return str(path)

    def _resolve_import(
        self,
        source_path: str,
        import_str: str,
        language: str,
    ) -> Optional[str]:
        """Resolve an import string to a file path in the repository.

        Language-aware resolution:
        - Python: module.path -> module/path.py
        - JS/TS: ./module or ../module -> .js/.ts/.jsx/.tsx
        - Java: com.example.Class -> com/example/Class.java
        - Go: package/path -> package/path.go
        """
        source_dir = Path(source_path).parent

        if language == "Python":
            return self._resolve_python_import(source_dir, import_str)
        elif language in ("JavaScript", "TypeScript"):
            return self._resolve_js_import(source_dir, import_str)
        elif language == "Java":
            return self._resolve_java_import(import_str)
        elif language == "Go":
            return self._resolve_go_import(source_dir, import_str)
        elif language == "Rust":
            return self._resolve_rust_import(source_dir, import_str)

        return None

    def _resolve_python_import(self, source_dir: Path, import_str: str) -> Optional[str]:
        """Resolve Python import to file path."""
        # Handle relative imports
        if import_str.startswith("."):
            parts = import_str.split(".")
            level = 0
            for part in parts:
                if part == "":
                    level += 1
                else:
                    break

            base = source_dir
            for _ in range(level - 1):
                base = base.parent

            module_parts = [p for p in parts if p]
            if not module_parts:
                return None

            rel_path = "/".join(module_parts)
        else:
            rel_path = import_str.replace(".", "/")

        # Try .py first, then __init__.py for packages
        candidates = [
            f"{rel_path}.py",
            f"{rel_path}/__init__.py",
            f"{rel_path}.pyi",
        ]

        for candidate in candidates:
            full = self._repo_path / candidate
            if full.exists():
                return candidate

        return None

    def _resolve_js_import(self, source_dir: Path, import_str: str) -> Optional[str]:
        """Resolve JS/TS import to file path."""
        if import_str.startswith("."):
            base = self._repo_path / source_dir / import_str
        else:
            # Node module - try to resolve in node_modules
            base = self._repo_path / "node_modules" / import_str

        # Try extensions
        extensions = [".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ""]
        for ext in extensions:
            candidate = base.with_suffix(ext) if ext else base
            if candidate.exists() and candidate.is_file():
                return str(candidate.relative_to(self._repo_path))

            # Try index files
            index_candidate = candidate / "index"
            for idx_ext in extensions:
                idx = index_candidate.with_suffix(idx_ext) if idx_ext else index_candidate
                if idx.exists() and idx.is_file():
                    return str(idx.relative_to(self._repo_path))

        return None

    def _resolve_java_import(self, import_str: str) -> Optional[str]:
        """Resolve Java import to file path."""
        rel_path = import_str.replace(".", "/") + ".java"
        full = self._repo_path / rel_path
        if full.exists():
            return rel_path
        return None

    def _resolve_go_import(self, source_dir: Path, import_str: str) -> Optional[str]:
        """Resolve Go import to file path."""
        if import_str.startswith("."):
            base = self._repo_path / source_dir / import_str
        else:
            base = self._repo_path / import_str

        # Try as file
        if base.with_suffix(".go").exists():
            return str(base.with_suffix(".go").relative_to(self._repo_path))

        # Try as directory with matching package name
        if base.is_dir():
            pkg_name = base.name
            candidate = base / f"{pkg_name}.go"
            if candidate.exists():
                return str(candidate.relative_to(self._repo_path))

        return None

    def _resolve_rust_import(self, source_dir: Path, import_str: str) -> Optional[str]:
        """Resolve Rust mod/use to file path."""
        if import_str.startswith("crate::") or import_str.startswith("self::"):
            parts = import_str.split("::")[1:]  # Skip crate/self prefix
            rel_path = "/".join(parts) + ".rs"
            full = self._repo_path / rel_path
            if full.exists():
                return rel_path

            # Try mod.rs in directory
            mod_path = self._repo_path / "/".join(parts) / "mod.rs"
            if mod_path.exists():
                return str(mod_path.relative_to(self._repo_path))

        return None
