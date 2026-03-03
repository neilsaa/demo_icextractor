import io

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from app.models.schemas import ExtractionResult

THIN = Side(style="thin", color="000000")
THIN_BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
FONT = Font(name="Yu Gothic", size=11)
CENTER = Alignment(horizontal="center", vertical="center")
VCENTER = Alignment(vertical="center")
WRAP_CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)

# Group fills matching the template exactly
FILLS = {
    "basic": PatternFill(start_color="BDD7EE", end_color="BDD7EE", fill_type="solid"),      # light blue-gray
    "function": PatternFill(start_color="F8CBAD", end_color="F8CBAD", fill_type="solid"),    # light orange
    "ratings": PatternFill(start_color="FFCCCC", end_color="FFCCCC", fill_type="solid"),     # light pink
    "supply": PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid"),      # light green
    "signal": PatternFill(start_color="CCCCFF", end_color="CCCCFF", fill_type="solid"),      # light lavender
    "app": PatternFill(start_color="FFCC99", end_color="FFCC99", fill_type="solid"),         # light tan
}

# Column layout: (start_col, end_col, row2_label, row3_label, fill_key, col_headers)
GROUPS = [
    (1, 2, "Terminal Basic Information", None, "basic", ["Pin Number", "Pin Name"]),
    (3, 4, "Terminal Function", None, "function", ["Terminal Type", "Direction"]),
    (5, 6, "Ratings", "Input Absolute Ratings", "ratings", ["Min", "Max"]),
    (7, 9, "Supply Voltage", None, "supply", ["Min", "Typ", "Max"]),
    (10, 12, "Signal Voltage(Analog)", None, "signal", ["Min", "Typ", "Max"]),
    (13, 15, "Application Information", None, "app", ["Termination Type", "Connected Filter Type", "Termination End Pin Name"]),
]

FIELD_MAP = [
    "pin_number", "pin_name",
    "terminal_type", "direction",
    "abs_rating_min", "abs_rating_max",
    "supply_voltage_min", "supply_voltage_typ", "supply_voltage_max",
    "signal_voltage_min", "signal_voltage_typ", "signal_voltage_max",
    "termination_type", "connected_filter_type", "termination_end_pin_name",
]

COL_WIDTHS = {
    "A": 12, "B": 33, "C": 21, "D": 16, "E": 12, "F": 9,
    "G": 9, "H": 9, "I": 9, "J": 9, "K": 9, "L": 9,
    "M": 21, "N": 9, "O": 9,
}


class ExcelService:
    def generate(self, result: ExtractionResult) -> bytes:
        wb = Workbook()
        ws = wb.active
        ws.title = "Sheet1"

        # Set column widths
        for col_letter, width in COL_WIDTHS.items():
            ws.column_dimensions[col_letter].width = width

        # Row 1: empty spacer
        # Row 2-3: group headers
        # Row 4: column headers
        # Row 5+: data

        for start, end, label2, label3, fill_key, col_headers in GROUPS:
            fill = FILLS[fill_key]

            # Row 2: main group header
            if label3 is not None:
                # Ratings has a two-level header
                ws.merge_cells(start_row=2, start_column=start, end_row=2, end_column=end)
                ws.merge_cells(start_row=3, start_column=start, end_row=3, end_column=end)
                cell2 = ws.cell(row=2, column=start, value=label2)
                cell2.font = FONT
                cell2.alignment = CENTER
                cell3 = ws.cell(row=3, column=start, value=label3)
                cell3.font = FONT
                cell3.alignment = CENTER
            else:
                # Other groups merge rows 2-3
                ws.merge_cells(start_row=2, start_column=start, end_row=3, end_column=end)
                cell2 = ws.cell(row=2, column=start, value=label2)
                cell2.font = FONT
                cell2.alignment = CENTER

            # Apply fill and border to all cells in the header region (rows 2-3)
            for r in range(2, 4):
                for c in range(start, end + 1):
                    cell = ws.cell(row=r, column=c)
                    cell.fill = fill
                    cell.border = THIN_BORDER
                    cell.font = FONT

            # Row 4: column headers
            for i, header in enumerate(col_headers):
                col = start + i
                cell = ws.cell(row=4, column=col, value=header)
                cell.font = FONT
                cell.fill = fill
                cell.border = THIN_BORDER
                # Wrap text for long headers
                if len(header) > 10:
                    cell.alignment = WRAP_CENTER
                else:
                    cell.alignment = VCENTER

        # Set row 4 height for tall headers
        ws.row_dimensions[4].height = 56

        # Set all cells to text format
        for row in ws.iter_rows(min_row=2, max_row=4, min_col=1, max_col=15):
            for cell in row:
                cell.number_format = "@"

        # Data rows
        for row_idx, pin in enumerate(result.pins, start=5):
            for col_idx, field in enumerate(FIELD_MAP, start=1):
                value = getattr(pin, field, None)
                cell = ws.cell(row=row_idx, column=col_idx, value=value or "")
                cell.font = FONT
                cell.border = THIN_BORDER
                cell.alignment = VCENTER
                cell.number_format = "@"

        buf = io.BytesIO()
        wb.save(buf)
        return buf.getvalue()
