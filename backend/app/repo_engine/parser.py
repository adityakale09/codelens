"""
CodeLens - Tree-sitter Parser
AST generation and symbol extraction using Tree-sitter.
"""

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple


# ---------------------------------------------------------------------------
# Data Structures
# ---------------------------------------------------------------------------
@dataclass
class Symbol:
    """Represents a code symbol (function, class, variable, etc.)."""
    name: str
    kind: str  # "function", "class", "method", "variable", "import"
    line: int
    column: int
    end_line: int = 0
    end_column: int = 0
    parent: Optional[str] = None
    docstring: Optional[str] = None
    signature: Optional[str] = None


@dataclass
class ParsedFile:
    """Result of parsing a single source file."""
    path: str
    language: str
    symbols: List[Symbol] = field(default_factory=list)
    imports: List[Symbol] = field(default_factory=list)
    ast_summary: Dict = field(default_factory=dict)
    parse_error: Optional[str] = None


# ---------------------------------------------------------------------------
# Language Parser Registry
# ---------------------------------------------------------------------------
class TreeSitterParser:
    """Tree-sitter based parser with lazy language loading.

    Supports Python, JavaScript, TypeScript, Java, Go, Rust, and more.
    Falls back to regex-based extraction when tree-sitter is unavailable.
    """

    # Language name -> tree-sitter language module mapping
    _LANGUAGE_MODULES: Dict[str, str] = {
        "Python": "tree_sitter_python",
        "JavaScript": "tree_sitter_javascript",
        "TypeScript": "tree_sitter_typescript",
        "Java": "tree_sitter_java",
        "Go": "tree_sitter_go",
        "Rust": "tree_sitter_rust",
        "C": "tree_sitter_c",
        "C++": "tree_sitter_cpp",
        "Ruby": "tree_sitter_ruby",
    }

    # Tree-sitter node type -> symbol kind mapping
    _NODE_KIND_MAP: Dict[str, str] = {
        "function_definition": "function",
        "function_declaration": "function",
        "method_definition": "method",
        "class_definition": "class",
        "class_declaration": "class",
        "variable_declaration": "variable",
        "lexical_declaration": "variable",
        "import_statement": "import",
        "import_declaration": "import",
        "import_from_statement": "import",
    }

    def __init__(self) -> None:
        self._parsers: Dict[str, any] = {}
        self._languages: Dict[str, any] = {}
        self._tree_sitter_available = self._check_tree_sitter()

    def _check_tree_sitter(self) -> bool:
        """Check if tree-sitter is installed."""
        try:
            import tree_sitter
            return True
        except ImportError:
            return False

    def _get_language(self, language: str) -> Optional[any]:
        """Lazy-load a tree-sitter language parser."""
        if not self._tree_sitter_available:
            return None

        if language in self._languages:
            return self._languages[language]

        module_name = self._LANGUAGE_MODULES.get(language)
        if not module_name:
            return None

        try:
            module = __import__(module_name)
            from tree_sitter import Language
            lang = Language(module.language())
            self._languages[language] = lang
            return lang
        except (ImportError, AttributeError):
            return None

    def _get_parser(self, language: str) -> Optional[any]:
        """Get or create a parser for a language."""
        if not self._tree_sitter_available:
            return None

        if language in self._parsers:
            return self._parsers[language]

        lang = self._get_language(language)
        if lang is None:
            return None

        try:
            from tree_sitter import Parser
            parser = Parser(lang)
            self._parsers[language] = parser
            return parser
        except ImportError:
            return None

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def parse_file(self, file_path: str, language: str) -> ParsedFile:
        """Parse a source file and extract symbols.

        Args:
            file_path: Path to source file.
            language: Detected language name.

        Returns:
            ParsedFile with extracted symbols and imports.
        """
        path = Path(file_path)
        if not path.exists():
            return ParsedFile(path=str(path), language=language, parse_error="File not found")

        try:
            source = path.read_text(encoding="utf-8", errors="ignore")
        except (OSError, UnicodeDecodeError) as exc:
            return ParsedFile(
                path=str(path),
                language=language,
                parse_error=f"Read error: {exc}",
            )

        # Try tree-sitter first
        parser = self._get_parser(language)
        if parser and source:
            return self._parse_with_tree_sitter(parser, source, str(path), language)

        # Fallback to regex-based extraction
        return self._parse_with_regex(source, str(path), language)

    # ------------------------------------------------------------------
    # Tree-sitter Parsing
    # ------------------------------------------------------------------
    def _parse_with_tree_sitter(
        self,
        parser: any,
        source: str,
        file_path: str,
        language: str,
    ) -> ParsedFile:
        """Parse source using tree-sitter AST."""
        try:
            tree = parser.parse(source.encode("utf-8"))
            root = tree.root_node
        except Exception as exc:
            return self._parse_with_regex(source, file_path, language)

        result = ParsedFile(path=file_path, language=language)

        self._walk_tree(root, result, source)
        result.ast_summary = {
            "node_count": self._count_nodes(root),
            "tree_depth": self._tree_depth(root),
        }

        return result

    def _walk_tree(self, node: any, result: ParsedFile, source: str) -> None:
        """Recursively walk AST and extract symbols."""
        kind = self._NODE_KIND_MAP.get(node.type)

        if kind:
            symbol = self._extract_symbol(node, source, kind)
            if symbol:
                if kind == "import":
                    result.imports.append(symbol)
                else:
                    result.symbols.append(symbol)

        for child in node.children:
            self._walk_tree(child, result, source)

    def _extract_symbol(self, node: any, source: str, kind: str) -> Optional[Symbol]:
        """Extract symbol details from an AST node."""
        # Find identifier child
        name = None
        for child in node.children:
            if child.type in ("identifier", "type_identifier"):
                name = source[child.start_byte:child.end_byte]
                break

        if not name:
            return None

        # Extract docstring (next sibling string literal for Python)
        docstring = None
        if kind in ("function", "method", "class"):
            docstring = self._extract_docstring(node, source)

        # Extract signature (first line of the node)
        lines = source[node.start_byte:node.end_byte].split("\n")
        signature = lines[0].strip() if lines else None

        return Symbol(
            name=name,
            kind=kind,
            line=node.start_point[0] + 1,
            column=node.start_point[1],
            end_line=node.end_point[0] + 1,
            end_column=node.end_point[1],
            docstring=docstring,
            signature=signature,
        )

    def _extract_docstring(self, node: any, source: str) -> Optional[str]:
        """Extract docstring from function/class body."""
        for child in node.children:
            if child.type in ("block", "suite"):
                for stmt in child.children:
                    if stmt.type == "expression_statement":
                        for expr in stmt.children:
                            if expr.type == "string":
                                return source[expr.start_byte:expr.end_byte].strip("'cccc\"\n")
        return None

    def _count_nodes(self, node: any) -> int:
        """Count total AST nodes."""
        count = 1
        for child in node.children:
            count += self._count_nodes(child)
        return count

    def _tree_depth(self, node: any) -> int:
        """Calculate maximum tree depth."""
        if not node.children:
            return 1
        return 1 + max(self._tree_depth(child) for child in node.children)

    # ------------------------------------------------------------------
    # Regex Fallback
    # ------------------------------------------------------------------
    def _parse_with_regex(self, source: str, file_path: str, language: str) -> ParsedFile:
        """Fallback symbol extraction using regex patterns."""
        result = ParsedFile(path=file_path, language=language)

        if language == "Python":
            result.symbols = self._extract_python_symbols(source)
            result.imports = self._extract_python_imports(source)
        elif language in ("JavaScript", "TypeScript"):
            result.symbols = self._extract_js_symbols(source)
            result.imports = self._extract_js_imports(source)
        elif language == "Java":
            result.symbols = self._extract_java_symbols(source)
            result.imports = self._extract_java_imports(source)
        else:
            # Generic function detection
            result.symbols = self._extract_generic_functions(source)

        return result

    def _extract_python_symbols(self, source: str) -> List[Symbol]:
        """Extract Python functions and classes via regex."""
        symbols = []

        # Functions and methods
        for match in re.finditer(r"^\s*def\s+(\w+)\s*\(", source, re.MULTILINE):
            line = source[:match.start()].count("\n") + 1
            symbols.append(Symbol(
                name=match.group(1),
                kind="function",
                line=line,
                column=match.start() - source.rfind("\n", 0, match.start()),
            ))

        # Classes
        for match in re.finditer(r"^\s*class\s+(\w+)", source, re.MULTILINE):
            line = source[:match.start()].count("\n") + 1
            symbols.append(Symbol(
                name=match.group(1),
                kind="class",
                line=line,
                column=match.start() - source.rfind("\n", 0, match.start()),
            ))

        return symbols

    def _extract_python_imports(self, source: str) -> List[Symbol]:
        """Extract Python imports via regex."""
        imports = []
        for match in re.finditer(r"^(?:from\s+(\S+)\s+)?import\s+(.+)$", source, re.MULTILINE):
            line = source[:match.start()].count("\n") + 1
            module = match.group(1) or ""
            names = match.group(2)
            imports.append(Symbol(
                name=f"{module}.{names}" if module else names,
                kind="import",
                line=line,
                column=0,
            ))
        return imports

    def _extract_js_symbols(self, source: str) -> List[Symbol]:
        """Extract JS/TS functions and classes via regex."""
        symbols = []

        # Functions: function name() or const name = () =>
        patterns = [
            r"(?:async\s+)?function\s+(\w+)",
            r"(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s+)?(?:\([^)]*\)|\w+)\s*=>",
            r"(\w+)\s*\(\s*[^)]*\)\s*\{",
        ]

        for pattern in patterns:
            for match in re.finditer(pattern, source):
                line = source[:match.start()].count("\n") + 1
                name = match.group(1)
                if name and not any(s.name == name and s.line == line for s in symbols):
                    symbols.append(Symbol(
                        name=name,
                        kind="function",
                        line=line,
                        column=match.start(),
                    ))

        # Classes
        for match in re.finditer(r"class\s+(\w+)", source):
            line = source[:match.start()].count("\n") + 1
            symbols.append(Symbol(
                name=match.group(1),
                kind="class",
                line=line,
                column=match.start(),
            ))

        return symbols

    def _extract_js_imports(self, source: str) -> List[Symbol]:
        """Extract JS/TS imports via regex."""
        imports = []
        for match in re.finditer(r"import\s+.*?\s+from\s+['']([^'']+)['']", source):
            line = source[:match.start()].count("\n") + 1
            imports.append(Symbol(
                name=match.group(1),
                kind="import",
                line=line,
                column=0,
            ))
        return imports

    def _extract_java_symbols(self, source: str) -> List[Symbol]:
        """Extract Java classes and methods via regex."""
        symbols = []

        for match in re.finditer(r"(?:public|private|protected)?\s*(?:static\s+)?(?:\w+\s+)?(\w+)\s*\(", source):
            line = source[:match.start()].count("\n") + 1
            name = match.group(1)
            if name and name[0].islower():
                kind = "method"
            else:
                kind = "class"
            symbols.append(Symbol(
                name=name,
                kind=kind,
                line=line,
                column=match.start(),
            ))

        return symbols

    def _extract_java_imports(self, source: str) -> List[Symbol]:
        """Extract Java imports via regex."""
        imports = []
        for match in re.finditer(r"import\s+([\w.]+)", source):
            line = source[:match.start()].count("\n") + 1
            imports.append(Symbol(
                name=match.group(1),
                kind="import",
                line=line,
                column=0,
            ))
        return imports

    def _extract_generic_functions(self, source: str) -> List[Symbol]:
        """Generic function extraction for unsupported languages."""
        symbols = []
        for match in re.finditer(r"(?:func|def|function|fn)\s+(\w+)", source):
            line = source[:match.start()].count("\n") + 1
            symbols.append(Symbol(
                name=match.group(1),
                kind="function",
                line=line,
                column=match.start(),
            ))
        return symbols
