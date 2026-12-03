import sys
from pathlib import Path
from typing import Any

# Ensure Python can see the local directory
sys.path.append(str(Path(__file__).resolve().parent))

# IMPORT FROM YOUR EX2 FILE, NOT EX1
from ex2.data_pipeline import CSVExport, DataStream, JSONExport

if __name__ == "__main__":
    ds = DataStream()
    # Your execution logic here...
    csv_plugin = CSVExport()
    ds.output_pipeline(3, csv_plugin)  # Will work perfectly now