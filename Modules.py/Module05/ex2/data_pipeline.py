from ex1.data_stream import (
    LogProcessor,
    TextProcessor,
    NumericProcessor,
)
from ex1.data_stream import DataStream as BaseDataStream
import sys
from pathlib import Path
from typing import Protocol
sys.path.append(str(Path(__file__).resolve().parent.parent))


class ExportPlugin(Protocol):
    def process_output(self, data: list[tuple[int, str]]) -> None:
        ...


class CSVExport:
    def process_output(self, data: list[tuple[int, str]]) -> None:
        if not data:
            return
        print("CSV Output:")
        values = [str(item[1]) for item in data]
        print(",".join(values))


class JSONExport:
    def process_output(self, data: list[tuple[int, str]]) -> None:
        if not data:
            return
        print("JSON Output:")
        pairs = [f'"item_{rank}": "{value}"' for rank, value in data]
        print("{" + ", ".join(pairs) + "}")


class DataStream(BaseDataStream):
    def output_pipeline(self, nb: int, plugin: ExportPlugin) -> None:
        for proc in self._processors:
            consumed_data: list[tuple[str, int]] = []

            items_left = len(getattr(proc, "_items", []))
            to_consume = min(nb, items_left)

            for _ in range(to_consume):
                consumed_data.append(proc.output())
            if consumed_data:
                plugin.process_output(consumed_data)


if __name__ == "__main__":
    print("=== Code Nexus - Data Pipeline ===")
    print("Initialize Data Stream...")

    ds = DataStream()
    ds.print_processors_stats()

    print("Registering Processors")
    ds.register_processor(NumericProcessor())
    ds.register_processor(TextProcessor())
    ds.register_processor(LogProcessor())

    batch1_data = [
        'Hello world',
        [3.14, -1, 2.71],
        [
            {'log_level': lvl, "log_message": msg} for lvl, msg in [
                ('WARNING', 'Telnet access! Use ssh instead'),
                ('INOF', 'User wil is connected')
            ]
        ],
        42,
        ['Hi', 'five']
    ]

    print("Send first batch of data on stream: ...")
    ds.process_stream(batch1_data)
    ds.print_processors_stats()

    print("Send 3 processed data from each processor to a CSV plugin:")
    csv_plugin = CSVExport()
    ds.output_pipeline(3, csv_plugin)
    ds.print_processors_stats()
