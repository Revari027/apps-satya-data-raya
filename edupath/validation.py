import csv
import io
import math
from dataclasses import dataclass, field
from datetime import date
from .config import FIELDS


@dataclass
class Result:
    rows: list = field(default_factory=list)
    errors: list = field(default_factory=list)
    preview: list = field(default_factory=list)
    duplicates: int = 0
    conflicts: int = 0

    def error(self, line, column, reason):
        self.errors.append({"Baris": line, "Kolom": column, "Alasan": reason})


def validate(records, students, topics, existing, today=None):
    result = Result()
    seen = dict(existing)
    for line, values in records:
        if len(result.preview) < 10:
            result.preview.append(dict(zip(FIELDS, values)))
        if len(values) != len(FIELDS):
            result.error(line, "Baris", "Diperlukan enam kolom.")
            continue
        values = [str(v).strip() for v in values]
        key, sid, tid, day, score, maximum = values
        before = len(result.errors)
        for col, value in zip(FIELDS, values):
            if not value:
                result.error(line, col, "Kolom wajib diisi.")
        for col, value, allowed in [("student_id", sid, students), ("topic_id", tid, topics)]:
            if value and value not in allowed:
                result.error(line, col, "ID belum terdaftar.")
        try:
            parsed = date.fromisoformat(day)
            if parsed.isoformat() != day or parsed > (today or date.today()):
                raise ValueError
        except ValueError:
            result.error(line, "evaluated_on", "Gunakan YYYY-MM-DD sampai hari ini.")
        numbers = []
        for col, value in zip(FIELDS[-2:], [score, maximum]):
            try:
                n = float(value)
                if not math.isfinite(n) or n < 0 or (col == "max_score" and n == 0):
                    raise ValueError
                numbers.append(n)
            except ValueError:
                result.error(line, col, "Periksa angka, rentang, dan maksimum positif.")
        if len(numbers) == 2 and numbers[0] > numbers[1]:
            result.error(line, "score", "Nilai melebihi maksimum.")
        if len(result.errors) != before:
            continue
        row = (key, sid, tid, day, *numbers)
        if key not in seen:
            result.rows.append(row)
            seen[key] = row
        elif row == seen[key]:
            result.duplicates += 1
        else:
            result.conflicts += 1
            result.error(line, "evaluation_id", "ID sudah digunakan untuk isi berbeda.")
    return result


def read_csv(raw, *context):
    result = Result()
    if len(raw) > 10_000_000:
        result.error(1, "Berkas", "Ukuran melebihi 10 MB.")
        return result
    try:
        reader = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
        if next(reader, None) != FIELDS:
            result.error(1, "Header", "Gunakan enam kolom sesuai template.")
            return result
        def records():
            for index, row in enumerate(reader, 1):
                if index > 100_000:
                    raise ValueError("Jumlah baris melebihi 100.000.")
                yield reader.line_num, row
        result = validate(records(), *context)
        if not result.preview:
            result.error(2, "Berkas", "Berkas belum berisi evaluasi.")
    except (ValueError, csv.Error) as exc:
        result.error(1, "Berkas", f"CSV tidak dapat dibaca. {exc}")
    return result
