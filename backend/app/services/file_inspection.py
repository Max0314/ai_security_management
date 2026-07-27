from __future__ import annotations

import csv
import io
import json
import zipfile
from dataclasses import dataclass
from pathlib import PurePath, PurePosixPath

from docx import Document
from openpyxl import load_workbook
from pypdf import PdfReader

from app.core.config import get_settings
from app.schemas.detection import FileScanMetadata


TEXT_EXTENSIONS = {
    ".txt",
    ".md",
    ".csv",
    ".json",
    ".jsonl",
    ".yaml",
    ".yml",
    ".xml",
    ".log",
    ".env",
    ".ini",
    ".conf",
    ".properties",
    ".toml",
    ".py",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".java",
    ".go",
    ".rs",
    ".c",
    ".cc",
    ".cpp",
    ".h",
    ".hpp",
    ".cs",
    ".php",
    ".rb",
    ".swift",
    ".kt",
    ".sql",
    ".vue",
    ".sh",
    ".ps1",
    ".bat",
}
SENSITIVE_BINARY_EXTENSIONS = {".p12", ".pfx", ".jks", ".keystore", ".key", ".pem"}
MAX_ARCHIVE_MEMBERS = 100
MAX_ARCHIVE_EXPANDED_BYTES = 10 * 1024 * 1024
MAX_XLSX_ROWS = 4_000
MAX_XLSX_COLUMNS = 120


@dataclass(frozen=True)
class FileInspection:
    content: str
    metadata: FileScanMetadata
    complete: bool
    issues: list[str]


class FileInspector:
    def __init__(self) -> None:
        self.settings = get_settings()

    def inspect(self, file_name: str, media_type: str, payload: bytes) -> FileInspection:
        safe_name = PurePath(file_name).name
        suffix = PurePath(safe_name).suffix.lower()
        issues: list[str] = []
        complete = True

        if len(payload) > self.settings.max_upload_bytes:
            raise ValueError(
                f"文件超过 {self.settings.max_upload_bytes // (1024 * 1024)} MB 扫描上限"
            )

        try:
            if suffix in TEXT_EXTENSIONS or self._looks_like_text(media_type):
                content = self._decode_text(payload)
                parser = "text"
            elif suffix == ".pdf":
                content, complete, issues = self._extract_pdf(payload)
                parser = "pypdf"
            elif suffix == ".docx":
                content = self._extract_docx(payload)
                parser = "python-docx"
            elif suffix == ".xlsx":
                content, complete, issues = self._extract_xlsx(payload)
                parser = "openpyxl"
            elif suffix == ".zip":
                content, complete, issues = self._extract_zip(payload)
                parser = "safe-zip"
            elif suffix in SENSITIVE_BINARY_EXTENSIONS:
                content = ""
                complete = False
                issues = ["敏感凭据文件为二进制格式，已按文件元数据直接阻断"]
                parser = "metadata-only"
            else:
                content = ""
                complete = False
                issues = [f"不支持解析 {suffix or '无扩展名'} 文件，无法证明内容安全"]
                parser = "unsupported"
        except (ValueError, RuntimeError, OSError, zipfile.BadZipFile) as exc:
            content = ""
            complete = False
            issues = [f"文件解析失败：{str(exc)[:160]}"]
            parser = "failed"

        if len(content) > self.settings.max_extracted_chars:
            content = content[: self.settings.max_extracted_chars]
            complete = False
            issues.append(f"提取文本超过 {self.settings.max_extracted_chars} 字符，已截断并按扫描不完整处理")
        if not content.strip() and suffix not in SENSITIVE_BINARY_EXTENSIONS and complete:
            complete = False
            issues.append("未提取到可扫描文本")

        metadata = FileScanMetadata(
            file_name=safe_name,
            media_type=media_type or "application/octet-stream",
            size_bytes=len(payload),
            extracted_chars=len(content),
            parser=parser,
        )
        return FileInspection(content=content, metadata=metadata, complete=complete, issues=issues)

    def _looks_like_text(self, media_type: str) -> bool:
        return media_type.startswith("text/") or media_type in {
            "application/json",
            "application/xml",
            "application/x-yaml",
            "application/yaml",
        }

    def _decode_text(self, payload: bytes) -> str:
        for encoding in ("utf-8-sig", "utf-8", "gb18030"):
            try:
                return payload.decode(encoding)
            except UnicodeDecodeError:
                continue
        raise ValueError("文本编码不是 UTF-8 或 GB18030")

    def _extract_pdf(self, payload: bytes) -> tuple[str, bool, list[str]]:
        reader = PdfReader(io.BytesIO(payload))
        if reader.is_encrypted:
            return "", False, ["PDF 已加密，无法完成内容扫描"]
        pages: list[str] = []
        issues: list[str] = []
        for index, page in enumerate(reader.pages):
            try:
                pages.append(page.extract_text() or "")
            except Exception:
                issues.append(f"第 {index + 1} 页文本提取失败")
        complete = not issues
        return "\n\n".join(pages), complete, issues

    def _extract_docx(self, payload: bytes) -> str:
        document = Document(io.BytesIO(payload))
        chunks: list[str] = []
        for paragraph in document.paragraphs:
            if paragraph.text.strip():
                chunks.append(paragraph.text)
        for table_index, table in enumerate(document.tables, start=1):
            chunks.append(f"[表格 {table_index}]")
            for row in table.rows:
                chunks.append(" | ".join(cell.text.replace("\n", " / ") for cell in row.cells))
        return "\n".join(chunks)

    def _extract_xlsx(self, payload: bytes) -> tuple[str, bool, list[str]]:
        workbook = load_workbook(io.BytesIO(payload), read_only=True, data_only=True)
        chunks: list[str] = []
        issues: list[str] = []
        complete = True
        for worksheet in workbook.worksheets:
            chunks.append(f"[工作表 {worksheet.title}]")
            for row_index, row in enumerate(
                worksheet.iter_rows(max_col=MAX_XLSX_COLUMNS, values_only=True),
                start=1,
            ):
                if row_index > MAX_XLSX_ROWS:
                    complete = False
                    issues.append(f"工作表 {worksheet.title} 超过 {MAX_XLSX_ROWS} 行，已截断")
                    break
                values = ["" if value is None else str(value) for value in row]
                if any(values):
                    chunks.append(" | ".join(values))
        workbook.close()
        return "\n".join(chunks), complete, issues

    def _extract_zip(self, payload: bytes) -> tuple[str, bool, list[str]]:
        archive = zipfile.ZipFile(io.BytesIO(payload))
        members = archive.infolist()
        if len(members) > MAX_ARCHIVE_MEMBERS:
            return "", False, [f"压缩包文件数超过 {MAX_ARCHIVE_MEMBERS} 个安全上限"]

        expanded = sum(member.file_size for member in members)
        if expanded > MAX_ARCHIVE_EXPANDED_BYTES:
            return "", False, ["压缩包解压后体积超过安全上限"]

        chunks: list[str] = []
        issues: list[str] = []
        for member in members:
            path = PurePosixPath(member.filename)
            if member.is_dir():
                continue
            if ".." in path.parts or path.is_absolute():
                issues.append(f"跳过不安全路径：{member.filename}")
                continue
            if member.flag_bits & 0x1:
                issues.append(f"文件已加密：{member.filename}")
                continue
            suffix = path.suffix.lower()
            if suffix not in TEXT_EXTENSIONS:
                continue
            raw = archive.read(member)
            try:
                text = self._decode_text(raw)
            except ValueError:
                issues.append(f"无法解码：{member.filename}")
                continue
            chunks.append(f"[压缩包文件 {member.filename}]\n{text}")
        complete = not issues
        if not chunks:
            complete = False
            issues.append("压缩包内没有可解析的文本文件")
        return "\n\n".join(chunks), complete, issues
