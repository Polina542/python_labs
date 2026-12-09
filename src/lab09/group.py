import csv
from pathlib import Path
from src.lab08.models import STUDENT_FIELDS, student_from_dict, validate_student

HEADER = STUDENT_FIELDS


def ensure_storage(path):
    path = Path(path)
    if not path.parent.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        with path.open("w", encoding="utf-8", newline="") as f:
            csv.writer(f).writerow(HEADER)


def load_students(path):
    path = Path(path)
    ensure_storage(path)
    with path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None or list(reader.fieldnames) != list(STUDENT_FIELDS):
            raise ValueError(
                "неверный заголовок CSV: ожидались колонки "
                f"{','.join(STUDENT_FIELDS)}"
            )
        rows = []
        for lineno, row in enumerate(reader, start=2):
            if None in row or any(v is None for v in row.values()):
                raise ValueError(
                    f"строка {lineno}: не совпадает с колонками {', '.join(STUDENT_FIELDS)}"
                )
            try:
                rows.append(student_from_dict(row))
            except ValueError as e:
                raise ValueError(f"строка {lineno}: некорректная запись — {e}")
    return rows


def save_students(path, students):
    path = Path(path)
    ensure_storage(path)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=STUDENT_FIELDS)
        writer.writeheader()
        for student in students:
            writer.writerow({field: student[field]
                            for field in STUDENT_FIELDS})


def list_students(path, sort_by=None):
    if sort_by not in (None, "fio", "gpa"):
        raise ValueError(
            f"неизвестная сортировка: {sort_by!r} (доступны None, 'fio', 'gpa')")
    students = load_students(path)
    if sort_by is None:
        return students
    return sorted(students, key=lambda s: s[sort_by])


def add_student(path, student):
    validate_student(student)
    students = load_students(path)
    students.append(student)
    save_students(path, students)


def find_students(path, substr):
    needle = substr.casefold()
    return [r for r in load_students(path) if needle in r["fio"].casefold()]


def remove_student(path, fio):
    students = load_students(path)
    kept = [s for s in students if s["fio"] != fio]
    removed = len(students) - len(kept)
    if removed:
        save_students(path, kept)
    return removed


def update_student(path, fio, **fields):
    unknown = set(fields) - set(STUDENT_FIELDS)
    if unknown:
        raise KeyError(f"неизвестные поля: {', '.join(sorted(unknown))}")

    students = load_students(path)
    for i, s in enumerate(students):
        if s["fio"] == fio:
            new_rec = dict(s)
            new_rec.update(fields)
            new_rec = student_from_dict(new_rec)
            students[i] = new_rec
            save_students(path, students)
            return True
    return False
