"""UTF-8 JSONL and CSV helpers, with validated model input and output."""
import csv
import json
from pathlib import Path
from typing import Iterable, TypeVar

from pydantic import BaseModel

ModelT = TypeVar("ModelT", bound=BaseModel)


def write_jsonl(path: str | Path, records: Iterable[BaseModel]) -> None:
    with Path(path).open("w", encoding="utf-8", newline="\n") as stream:
        for record in records:
            stream.write(record.model_dump_json(exclude_none=False) + "\n")


def read_jsonl(path: str | Path, model: type[ModelT]) -> list[ModelT]:
    with Path(path).open(encoding="utf-8") as stream:
        return [model.model_validate_json(line) for line in stream if line.strip()]


def write_csv(path: str | Path, records: Iterable[BaseModel], model: type[ModelT]) -> None:
    """Encode every cell as JSON, preserving null, lists and scalar types."""
    with Path(path).open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(model.model_fields))
        writer.writeheader()
        for record in records:
            data = record.model_dump(mode="json")
            writer.writerow({key: json.dumps(value, ensure_ascii=False) for key, value in data.items()})


def read_csv(path: str | Path, model: type[ModelT]) -> list[ModelT]:
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or len(reader.fieldnames) != len(set(reader.fieldnames)) or not set(reader.fieldnames).issubset(model.model_fields):
            raise ValueError("CSV header does not match model fields")
        return [model.model_validate({key: json.loads(value) for key, value in row.items()}) for row in reader]
