"""Author content and collect portable assets during export."""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from html import escape
from pathlib import Path
from textwrap import dedent
from typing import Union
from xml.dom import minidom
from xml.etree import ElementTree


def nonempty(value: str, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be a nonempty string")
    if any(ord(char) < 32 and char not in "\t\r\n" for char in value):
        raise ValueError(f"{label} contains an invalid control character")
    return value


@dataclass(frozen=True)
class Rich:
    kind: str
    value: str


Content = Union[str, Rich, tuple["Content", ...]]


def html(source: str) -> Rich:
    return Rich("html", nonempty(source, "HTML"))


def svg(source: str) -> Rich:
    return Rich("svg", nonempty(source, "SVG"))


def mermaid(source: str) -> Rich:
    return Rich("mermaid", nonempty(source, "Mermaid diagram"))


def svg_file(path: str | Path) -> Rich:
    return Rich("svg_file", str(Path(path).resolve()))


def image(path: str | Path) -> Rich:
    return Rich("image", str(Path(path).resolve()))


def check_svg(data: bytes) -> None:
    try:
        root = ElementTree.fromstring(data)
    except ElementTree.ParseError as exc:
        raise ValueError(f"Invalid SVG: {exc}") from exc
    if root.tag not in ("svg", "{http://www.w3.org/2000/svg}svg"):
        raise ValueError("Expected an SVG root element")


class Assets:
    def __init__(self, directory: Path):
        self.directory = directory
        self.files: dict[str, Path] = {}
        self.compiled: dict[Rich, str] = {}

    def render(self, value: Content) -> str:
        if isinstance(value, str):
            return escape(dedent(nonempty(value, "Card text")).strip(), quote=False)
        if isinstance(value, tuple) and value:
            return "".join(f"<div>{self.render(block)}</div>" for block in value)
        if not isinstance(value, Rich):
            raise TypeError("Expected text, rich content, or a nonempty tuple of blocks")
        if value not in self.compiled:
            self.compiled[value] = self._rich(value)
        return self.compiled[value]

    def _rich(self, value: Rich) -> str:
        if value.kind == "html":
            return value.value
        if value.kind == "svg":
            check_svg(value.value.encode())
            # XML normalizes multiline attributes, including paths from generated diagrams.
            with minidom.parseString(value.value) as document:
                return document.documentElement.toxml()
        if value.kind == "mermaid":
            try:
                import mermaidx
            except ImportError as exc:
                raise RuntimeError("Install ankirune[mermaid] to export Mermaid diagrams") from exc
            data = mermaidx.render(value.value).svg().encode()
            suffix = ".svg"
        else:
            path = Path(value.value)
            data = path.read_bytes()
            suffix = path.suffix.lower()
            if value.kind == "svg_file":
                check_svg(data)
                suffix = ".svg"
            elif suffix not in {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".avif"}:
                raise ValueError(f"Unsupported raster image format: {path}")
        name = f"ankirune-{sha256(data).hexdigest()}{suffix}"
        if name not in self.files:
            target = self.directory / name
            target.write_bytes(data)
            self.files[name] = target
        return f'<img src="{name}" alt="">'
