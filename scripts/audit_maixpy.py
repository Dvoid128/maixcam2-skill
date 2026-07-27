#!/usr/bin/env python3
"""Static guardrails for MaixPy v4 application source files."""

from __future__ import annotations

import argparse
import ast
from dataclasses import dataclass
from pathlib import Path
import re
import sys


LEGACY_MODULES = {"sensor", "lcd", "LCD", "Maix"}
FRAMEBUFFER_RE = re.compile(r"/dev/fb(?:\d+)?")


@dataclass(frozen=True)
class Finding:
    level: str
    path: Path
    line: int
    code: str
    message: str


def dotted_name(node: ast.AST) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        base = dotted_name(node.value)
        return f"{base}.{node.attr}" if base else node.attr
    return ""


def is_truthy_constant(node: ast.AST) -> bool:
    return isinstance(node, ast.Constant) and bool(node.value)


def contains_need_exit(node: ast.AST) -> bool:
    return any(
        isinstance(child, ast.Call) and dotted_name(child.func).endswith("app.need_exit")
        for child in ast.walk(node)
    )


class Auditor(ast.NodeVisitor):
    def __init__(self, path: Path, source: str) -> None:
        self.path = path
        self.source = source
        self.findings: list[Finding] = []
        self.loop_depth = 0

    def add(self, level: str, node: ast.AST, code: str, message: str) -> None:
        self.findings.append(Finding(level, self.path, getattr(node, "lineno", 1), code, message))

    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            root = alias.name.split(".", 1)[0]
            if root in LEGACY_MODULES:
                self.add("ERROR", node, "legacy-import", f"旧版模块 {alias.name!r}；改用 from maix import ...")
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        root = (node.module or "").split(".", 1)[0]
        if root in LEGACY_MODULES:
            self.add("ERROR", node, "legacy-import", f"旧版模块 {node.module!r}；改用 maix v4 API")
        self.generic_visit(node)

    def visit_While(self, node: ast.While) -> None:
        if is_truthy_constant(node.test) and not contains_need_exit(node):
            self.add("ERROR", node, "unbounded-loop", "永久循环没有 app.need_exit() 退出路径")
        self.loop_depth += 1
        self.generic_visit(node)
        self.loop_depth -= 1

    def visit_Call(self, node: ast.Call) -> None:
        name = dotted_name(node.func)
        if name.endswith("app.set_exit_flag") and self.loop_depth:
            if node.args and isinstance(node.args[0], ast.Constant) and node.args[0].value is False:
                self.add("ERROR", node, "exit-reset-in-loop", "禁止在循环内清除退出标志")
        if self.loop_depth and (name.endswith(".to_numpy") or name in {"image.image2cv", "image.cv2image"}):
            self.add("WARNING", node, "hot-loop-copy", f"热循环中的 {name} 可能产生拷贝/映射成本")
        if self.loop_depth >= 2 and name.endswith(".get_pixel"):
            self.add("WARNING", node, "pixel-loop", "嵌套循环逐像素读取通常会严重降低 FPS")
        if name.endswith("display.Display"):
            for keyword in node.keywords:
                if keyword.arg == "device" and isinstance(keyword.value, ast.Constant):
                    if FRAMEBUFFER_RE.search(str(keyword.value.value)):
                        self.add("ERROR", node, "framebuffer", "禁止把 /dev/fb* 传给 Display")
        self.generic_visit(node)


def audit_file(path: Path) -> list[Finding]:
    source = path.read_text(encoding="utf-8")
    findings: list[Finding] = []
    for index, line in enumerate(source.splitlines(), 1):
        if FRAMEBUFFER_RE.search(line):
            findings.append(Finding("ERROR", path, index, "framebuffer", "禁止访问 /dev/fb*"))
    try:
        tree = ast.parse(source, filename=str(path))
    except SyntaxError as exc:
        findings.append(Finding("ERROR", path, exc.lineno or 1, "syntax", exc.msg))
        return findings
    auditor = Auditor(path, source)
    auditor.visit(tree)
    findings.extend(auditor.findings)
    return sorted(set(findings), key=lambda item: (item.line, item.level, item.code))


def python_files(target: Path) -> list[Path]:
    if target.is_file():
        return [target] if target.suffix == ".py" else []
    return sorted(path for path in target.rglob("*.py") if not any(part.startswith(".") for part in path.parts))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path, help="MaixPy .py file or project directory")
    args = parser.parse_args()
    target = args.target.resolve()
    if not target.exists():
        parser.error(f"target does not exist: {target}")
    files = python_files(target)
    if not files:
        parser.error(f"no Python files found: {target}")

    findings = [finding for path in files for finding in audit_file(path)]
    for item in findings:
        print(f"{item.level} {item.path}:{item.line} [{item.code}] {item.message}")
    errors = sum(item.level == "ERROR" for item in findings)
    warnings = sum(item.level == "WARNING" for item in findings)
    print(f"Audited {len(files)} file(s): {errors} error(s), {warnings} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

