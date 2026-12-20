from dataclasses import dataclass
from enum import StrEnum, auto
from io import BytesIO
from pathlib import Path

from pypdf import PdfWriter
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


class BookmarkNameMode(StrEnum):
    SAME_AS_FILENAME = auto()


@dataclass(frozen=True, kw_only=True, slots=True)
class FilePathWithBookmark:
    file_path: str
    bookmark_name_or_mode: str | BookmarkNameMode = BookmarkNameMode.SAME_AS_FILENAME


def make_title_page(title: str, font_size: int = 36) -> BytesIO:
    buffer = BytesIO()
    width, height = A4
    pdf = canvas.Canvas(buffer, pagesize=A4)
    pdf.setFont("Helvetica-Bold", font_size)
    pdf.drawCentredString(width / 2, height / 2 - font_size * 0.35, title)
    pdf.save()
    buffer.seek(0)
    return buffer


def resolve_bookmark_name(filepath_with_bookmark: FilePathWithBookmark) -> str:
    value = filepath_with_bookmark.bookmark_name_or_mode
    if value == BookmarkNameMode.SAME_AS_FILENAME:
        return Path(filepath_with_bookmark.file_path).name
    if isinstance(value, str):
        return value
    raise ValueError(f"Invalid: {filepath_with_bookmark}")


def merge_pdfs(
    *,
    merged_filepath: Path,
    filepaths_with_bookmarks: list[FilePathWithBookmark],
) -> None:
    with PdfWriter() as writer:
        for entry in filepaths_with_bookmarks:
            bookmark_name = resolve_bookmark_name(entry)
            writer.append(make_title_page(bookmark_name), outline_item=bookmark_name)
            writer.append(entry.file_path)
        writer.write(merged_filepath)


if __name__ == "__main__":
    filepaths_with_bookmarks = [
        FilePathWithBookmark(file_path="pdfs/Anmeldebestätigung.pdf"),
    ]
    merge_pdfs(
        merged_filepath=Path("output.pdf"),
        filepaths_with_bookmarks=filepaths_with_bookmarks,
    )