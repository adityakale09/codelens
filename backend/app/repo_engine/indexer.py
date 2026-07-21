"""
CodeLens - Repository Indexer
Orchestrates the full Repository Intelligence Pipeline:
  Language Detection -> AST Parsing -> Symbol Extraction -> 
  Dependency Graph -> Structured Index
"""

import os
from pathlib import Path
from typing import Dict, List, Optional, Any

from app.repo_engine.detector import LanguageDetector, EXTENSION_MAP
from app.repo_engine.parser import TreeSitterParser, ParsedFile
from app.repo_engine.graph import DependencyGraphBuilder


class RepositoryIndexer:
    """Indexes a repository and produces structured metadata.

    This is the main entry point for the Repository Intelligence Engine.
    It runs the full pipeline and returns a structured result suitable
    for storage and AI consumption.
    """

    def __init__(self, repo_path: str) -> None:
        self._repo_path = Path(repo_path)
        self._detector = LanguageDetector(repo_path)
        self._parser = TreeSitterParser()

    # ------------------------------------------------------------------
    # Main Pipeline
    # ------------------------------------------------------------------
    def index(self) -> Dict[str, Any]:
        """Run the complete indexing pipeline.

        Returns:
            Structured dict with:
            - language_stats: Language detection results
            - symbol_index: Extracted symbols per file
            - architecture_map: Dependency graph and metrics
            - summary: High-level repository overview
            - errors: Any errors encountered during indexing
        """
        result = {
            "language_stats": {},
            "symbol_index": {},
            "architecture_map": {},
            "summary": {},
            "errors": [],
        }

        # Stage 1: Language Detection
        try:
            result["language_stats"] = self._detector.detect()
        except Exception as exc:
            result["errors"].append(f"Language detection failed: {exc}")
            result["language_stats"] = {
                "languages": {},
                "total_files": 0,
                "total_lines": 0,
                "primary_language": "Unknown",
            }

        # Stage 2: Parse source files and extract symbols
        parsed_files, parse_errors = self._parse_source_files()
        result["errors"].extend(parse_errors)
        result["symbol_index"] = self._build_symbol_index(parsed_files)

        # Stage 3: Build dependency graph
        try:
            graph = self._build_dependency_graph(parsed_files)
            result["architecture_map"] = self._serialize_graph(graph)
        except Exception as exc:
            result["errors"].append(f"Dependency graph build failed: {exc}")
            result["architecture_map"] = {
                "nodes": [],
                "edges": [],
                "cycles": [],
                "entry_points": [],
                "isolated_modules": [],
            }

        # Stage 4: Summary
        result["summary"] = self._build_summary(result, parsed_files)

        return result

    # ------------------------------------------------------------------
    # Stage 2: Parsing
    # ------------------------------------------------------------------
    def _parse_source_files(self) -> tuple[List[ParsedFile], List[str]]:
        """Parse all source files and extract symbols.

        Returns:
            Tuple of (parsed_files, error_messages).
        """
        parsed_files: List[ParsedFile] = []
        errors: List[str] = []

        # Get list of source files from detector walk
        for file_path in self._detector._walk_source_files():
            language = self._detector._detect_file_language(file_path)
            if not language:
                continue

            try:
                parsed = self._parser.parse_file(str(file_path), language)
                parsed_files.append(parsed)
                if parsed.parse_error:
                    errors.append(f"{parsed.path}: {parsed.parse_error}")
            except Exception as exc:
                errors.append(f"{file_path}: Parse exception: {exc}")

        return parsed_files, errors

    def _build_symbol_index(self, parsed_files: List[ParsedFile]) -> Dict[str, Any]:
        """Build a structured symbol index from parsed files.

        Returns:
            Dict mapping file paths to their symbols and imports.
        """
        index: Dict[str, Any] = {}

        for parsed in parsed_files:
            file_entry = {
                "language": parsed.language,
                "symbols": [
                    {
                        "name": s.name,
                        "kind": s.kind,
                        "line": s.line,
                        "column": s.column,
                        "signature": s.signature,
                        "docstring": s.docstring,
                    }
                    for s in parsed.symbols
                ],
                "imports": [
                    {"name": i.name, "line": i.line}
                    for i in parsed.imports
                ],
                "ast_summary": parsed.ast_summary,
            }
            index[parsed.path] = file_entry

        return index

    # ------------------------------------------------------------------
    # Stage 3: Dependency Graph
    # ------------------------------------------------------------------
    def _build_dependency_graph(
        self,
        parsed_files: List[ParsedFile],
    ) -> "DependencyGraph":
        """Build module-level dependency graph from parsed files."""
        builder = DependencyGraphBuilder(str(self._repo_path))

        for parsed in parsed_files:
            symbols = [s.name for s in parsed.symbols if s.kind != "import"]
            imports = [i.name for i in parsed.imports]
            builder.add_module(parsed.path, parsed.language, symbols, imports)

        return builder.build()

    def _serialize_graph(self, graph: "DependencyGraph") -> Dict[str, Any]:
        """Serialize dependency graph to JSON-compatible dict."""
        return {
            "nodes": graph.nodes,
            "edges": graph.edges,
            "cycles": graph.cycles,
            "entry_points": graph.entry_points,
            "isolated_modules": graph.isolated_modules,
            "centrality": graph.centrality,
            "metrics": {
                "total_modules": len(graph.nodes),
                "total_dependencies": len(graph.edges),
                "cycle_count": len(graph.cycles),
                "entry_point_count": len(graph.entry_points),
                "isolated_count": len(graph.isolated_modules),
            },
        }

    # ------------------------------------------------------------------
    # Stage 4: Summary
    # ------------------------------------------------------------------
    def _build_summary(
        self,
        result: Dict[str, Any],
        parsed_files: List[ParsedFile],
    ) -> Dict[str, Any]:
        """Build a high-level repository summary."""
        lang_stats = result["language_stats"]
        arch_map = result["architecture_map"]

        # Count symbols by kind
        symbol_counts: Dict[str, int] = {}
        for file_data in result.get("symbol_index", {}).values():
            for sym in file_data.get("symbols", []):
                kind = sym["kind"]
                symbol_counts[kind] = symbol_counts.get(kind, 0) + 1

        return {
            "primary_language": lang_stats.get("primary_language", "Unknown"),
            "total_files": lang_stats.get("total_files", 0),
            "total_lines": lang_stats.get("total_lines", 0),
            "languages_detected": list(lang_stats.get("languages", {}).keys()),
            "total_symbols": sum(symbol_counts.values()),
            "symbol_breakdown": symbol_counts,
            "total_modules": arch_map.get("metrics", {}).get("total_modules", 0),
            "total_dependencies": arch_map.get("metrics", {}).get("total_dependencies", 0),
            "has_cycles": len(arch_map.get("cycles", [])) > 0,
            "cycle_count": len(arch_map.get("cycles", [])),
            "entry_points": arch_map.get("entry_points", []),
        }
