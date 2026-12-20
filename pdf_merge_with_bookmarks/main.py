import enum
import unicodedata
from collections.abc import Collection
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from typing import assert_never

from pypdf import PdfWriter
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

_PROJECT_DIRECTORY = Path(__file__).parent
_TITLE_FONT_NAME = "Helvetica-Bold"
_TITLE_LINE_DISTANCE = 45
_TITLE_MAX_FONT_SIZE = 36
_TITLE_SIDE_MARGIN = 50


class BookmarkNameMode(enum.Enum):
    SAME_AS_FILENAME = enum.auto()


@dataclass(frozen=True, kw_only=True, slots=True)
class FilePathWithBookmark:
    file_path: Path
    bookmark_name_or_mode: str | BookmarkNameMode = BookmarkNameMode.SAME_AS_FILENAME


def _build_title_page(*, title: str) -> BytesIO:
    buffer = BytesIO()
    width, height = A4
    pdf = canvas.Canvas(buffer, pagesize=A4)
    title_width = pdf.stringWidth(title, _TITLE_FONT_NAME, _TITLE_MAX_FONT_SIZE)
    available_width = width - 2 * _TITLE_SIDE_MARGIN
    font_size = _TITLE_MAX_FONT_SIZE * available_width / max(title_width, available_width)
    pdf.setFont(_TITLE_FONT_NAME, font_size)
    pdf.drawCentredString(width / 2, height / 2 - font_size * 0.35, title)
    for line_y in (height / 2 + _TITLE_LINE_DISTANCE, height / 2 - _TITLE_LINE_DISTANCE):
        pdf.line(_TITLE_SIDE_MARGIN, line_y, width - _TITLE_SIDE_MARGIN, line_y)
    pdf.save()
    buffer.seek(0)
    return buffer


def _resolve_bookmark_name(*, filepath_with_bookmark: FilePathWithBookmark) -> str:
    match filepath_with_bookmark.bookmark_name_or_mode:
        case BookmarkNameMode.SAME_AS_FILENAME:
            return unicodedata.normalize("NFC", filepath_with_bookmark.file_path.stem)
        case str() as bookmark_name:
            return bookmark_name
        case unreachable:
            assert_never(unreachable)


def _build_section(*, title: str, file_path: Path) -> BytesIO:
    buffer = BytesIO()
    with PdfWriter() as writer:
        writer.append(_build_title_page(title=title))
        writer.append(file_path)
        writer.write(buffer)
    buffer.seek(0)
    return buffer


def _load_default_filepaths_with_bookmarks() -> list[FilePathWithBookmark]:
    file_paths = (_PROJECT_DIRECTORY / "pdfs").glob("*.pdf", case_sensitive=False)
    return [
        FilePathWithBookmark(file_path=file_path)
        for file_path in sorted(file_paths, key=lambda path: path.stem)
    ]


def merge_pdfs(
    *,
    merged_filepath: Path,
    filepaths_with_bookmarks: Collection[FilePathWithBookmark] | None = None,
) -> None:
    entries = (
        _load_default_filepaths_with_bookmarks()
        if filepaths_with_bookmarks is None
        else filepaths_with_bookmarks
    )
    if len(entries) == 0:
        raise ValueError("No PDFs to merge")
    with PdfWriter() as writer:
        for entry in entries:
            bookmark_name = _resolve_bookmark_name(filepath_with_bookmark=entry)
            section = _build_section(title=bookmark_name, file_path=entry.file_path)
            writer.append(section, outline_item=bookmark_name)
        writer.write(merged_filepath)


if __name__ == "__main__":
    merge_pdfs(merged_filepath=_PROJECT_DIRECTORY / "output.pdf", filepaths_with_bookmarks=None)
