import openpyxl

from .utils import BaseParser


class Parser(BaseParser):
    """Extract text from Excel files (.xlsx)."""

    def extract(self, filename, **kwargs):
        # Read-only mode only visits rows and cells that are in the file, not
        # every cell in the area that the sheet claims to use
        workbook = openpyxl.load_workbook(filename, data_only=True, read_only=True)
        try:
            return self._extract_worksheets(workbook)
        finally:
            workbook.close()

    def _extract_worksheets(self, workbook):
        output = "\n"
        for worksheet in workbook.worksheets:
            worksheet.reset_dimensions()

            for row in worksheet.iter_rows(values_only=True):
                non_empty_values = []
                for value in row:
                    if value is None or value is False:
                        continue
                    if isinstance(value, bool):
                        value = "1"
                    elif isinstance(value, (int, float)):
                        # Convert to float to preserve decimal format (e.g., 83 -> 83.0)
                        value = str(float(value))
                    else:
                        value = str(value)
                    non_empty_values.append(value)
                if non_empty_values:
                    output += " ".join(non_empty_values) + "\n"

        return output
