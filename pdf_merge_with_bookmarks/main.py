from dataclasses import dataclass
from io import BytesIO
from pathlib import Path

from pypdf import PdfWriter
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from enum import StrEnum, auto


class BookmarkNameMode(StrEnum):
  SAME_AS_FILENAME = auto()

@dataclass(frozen=True, kw_only=True, slots=True)
class FilePathWithBookmark:
    file_path: str
    bookmark_name: str


def make_title_page(title: str, font_size: int = 36) -> BytesIO:
    buffer = BytesIO()
    width, height = A4
    pdf = canvas.Canvas(buffer, pagesize=A4)
    pdf.setFont("Helvetica-Bold", font_size)
    pdf.drawCentredString(width / 2, height / 2 - font_size * 0.35, title)
    pdf.save()
    buffer.seek(0)
    return buffer


def merge_pdfs(
    *,
    merged_filepath: Path,
    filepaths_with_bookmarks: list[FilePathWithBookmark],
) -> None:
    with PdfWriter() as writer:
        for entry in filepaths_with_bookmarks:
            writer.append(make_title_page(entry.bookmark_name), outline_item=entry.bookmark_name)
            writer.append(entry.file_path)
        writer.write(merged_filepath)


if __name__ == "__main__":
  filepaths_with_bookmarks=[
    FilePathWithBookmark(file_path="pdfs/Anmeldebestätigung.pdf", bookmark_name="testing")
  ]
  merge_pdfs(
      merged_filepath=Path("merged_with_bookmarks.pdf"),
      filepaths_with_bookmarks=filepaths_with_bookmarks,
  )
