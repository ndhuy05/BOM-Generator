"""Build the BOM .xlsx in memory using openpyxl."""
from __future__ import annotations

from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from ..schemas import Material

_HEADERS = ["#", "Material", "Specification", "Quantity", "Unit",
            "Estimated Price", "Supplier", "Source URL"]
_HEADER_FILL = PatternFill(start_color="305496", end_color="305496", fill_type="solid")
_HEADER_FONT = Font(color="FFFFFF", bold=True)


def build_xlsx(materials: list[Material]) -> bytes:
    """Return the spreadsheet bytes for the given materials."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Bill of Materials"

    ws.append(_HEADERS)
    for col_idx, _ in enumerate(_HEADERS, start=1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = _HEADER_FILL
        cell.font = _HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center")

    for i, m in enumerate(materials, start=1):
        ws.append([
            i,
            m.name,
            m.specification,
            m.quantity,
            m.unit,
            m.price or "",
            m.supplier or "",
            m.source_url or "",
        ])

    # Column widths
    widths = [5, 32, 32, 10, 8, 18, 28, 40]
    for idx, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(idx)].width = w

    ws.freeze_panes = "A2"

    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()
