"""Parse and write Star Citizen global.ini while preserving encoding details."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


UTF8_BOM = b"\xef\xbb\xbf"


@dataclass
class IniLine:
    kind: str  # blank, comment, entry, other
    raw: str
    key: str | None = None
    value: str | None = None


@dataclass
class IniDocument:
    lines: list[IniLine] = field(default_factory=list)
    has_bom: bool = False
    newline: str = "\r\n"
    trailing_newline: bool = True
    encoding: str = "utf-8"

    def entries(self) -> list[IniLine]:
        return [line for line in self.lines if line.kind == "entry"]

    def get(self, key: str) -> str | None:
        for line in self.lines:
            if line.kind == "entry" and line.key == key:
                return line.value
        return None

    def set_value(self, key: str, value: str) -> bool:
        changed = False
        for line in self.lines:
            if line.kind == "entry" and line.key == key:
                if line.value != value:
                    line.value = value
                    line.raw = f"{key}={value}"
                    changed = True
        return changed

    def keys(self) -> list[str]:
        return [line.key for line in self.lines if line.kind == "entry" and line.key is not None]


def detect_newline(text: str) -> str:
    if "\r\n" in text:
        return "\r\n"
    if "\n" in text:
        return "\n"
    if "\r" in text:
        return "\r"
    return "\r\n"


def parse_ini_bytes(data: bytes) -> IniDocument:
    has_bom = data.startswith(UTF8_BOM)
    payload = data[len(UTF8_BOM) :] if has_bom else data
    text = payload.decode("utf-8")
    newline = detect_newline(text)
    trailing_newline = text.endswith(("\n", "\r"))
    if text == "":
        raw_lines: list[str] = []
    else:
        normalized = text.replace("\r\n", "\n").replace("\r", "\n")
        raw_lines = normalized.split("\n")
        if trailing_newline and raw_lines and raw_lines[-1] == "":
            raw_lines = raw_lines[:-1]

    lines: list[IniLine] = []
    for raw in raw_lines:
        stripped = raw.lstrip()
        if raw == "":
            lines.append(IniLine(kind="blank", raw=raw))
        elif stripped.startswith(";") or stripped.startswith("#"):
            lines.append(IniLine(kind="comment", raw=raw))
        elif "=" in raw:
            key, value = raw.split("=", 1)
            lines.append(IniLine(kind="entry", raw=raw, key=key, value=value))
        else:
            lines.append(IniLine(kind="other", raw=raw))

    return IniDocument(
        lines=lines,
        has_bom=has_bom,
        newline=newline,
        trailing_newline=trailing_newline,
    )


def parse_ini_file(path: Path) -> IniDocument:
    return parse_ini_bytes(path.read_bytes())


def render_ini(doc: IniDocument, force_bom: bool | None = None) -> bytes:
    rendered: list[str] = []
    for line in doc.lines:
        if line.kind == "entry" and line.key is not None and line.value is not None:
            rendered.append(f"{line.key}={line.value}")
        else:
            rendered.append(line.raw)
    text = doc.newline.join(rendered)
    if doc.trailing_newline:
        text += doc.newline
    payload = text.encode("utf-8")
    use_bom = doc.has_bom if force_bom is None else force_bom
    if use_bom:
        return UTF8_BOM + payload
    return payload


def write_ini_file(path: Path, doc: IniDocument, force_bom: bool | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(render_ini(doc, force_bom=force_bom))


def extract_mission_tokens(value: str) -> list[str]:
    tokens: list[str] = []
    start = 0
    while True:
        idx = value.find("~mission(", start)
        if idx < 0:
            break
        end = value.find(")", idx)
        if end < 0:
            tokens.append(value[idx:])
            break
        tokens.append(value[idx : end + 1])
        start = end + 1
    return tokens
