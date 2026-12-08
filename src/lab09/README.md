# ЛР9 — «База данных» на CSV: CRUD-функции над students.csv и CLI

## 1. `group.py`

```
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
    needle = substr.lower()
    return [r for r in load_students(path) if needle in r["fio"].lower()]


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
```

## 2. `cli_students.py`

```
import argparse
import sys
from src.lab08.models import format_student, student_from_dict
from src.lab09.group import add_student, ensure_storage, find_students, list_students, remove_student, update_student

DEFAULT_DB = "data/lab09/students.csv"


def cmd_add(db: str, fio: str, birthdate: str, group: str, gpa: str) -> None:
    """добавляет студента в хранилище"""
    student = student_from_dict({
        "fio": fio,
        "birthdate": birthdate,
        "group": group,
        "gpa": gpa,
    })
    add_student(db, student)
    print(f"Добавлен: {format_student(student)}")


def cmd_list(db: str, sort: str | None) -> None:
    """выводит студентов по одной записи на строку"""
    for student in list_students(db, sort):
        print(format_student(student))


def cmd_find(db: str, q: str) -> None:
    """ищет студентов по подстроке ФИО"""
    results = find_students(db, q)
    if not results:
        print(f"По запросу «{q}» ничего не найдено", file=sys.stderr)
        sys.exit(1)
    for student in results:
        print(format_student(student))


def cmd_remove(db: str, fio: str) -> None:
    """удаляет всех студентов с таким ФИО"""
    removed = remove_student(db, fio)
    print(f"Удалено записей: {removed}")


def cmd_update(db: str, fio: str, gpa: str | None, group: str | None,
               birthdate: str | None) -> None:
    """обновляет поля первой записи с таким ФИО"""
    fields = {}
    if gpa is not None:
        fields["gpa"] = gpa
    if group is not None:
        fields["group"] = group
    if birthdate is not None:
        fields["birthdate"] = birthdate
    if not fields:
        raise ValueError(
            "нечего обновлять: укажите хотя бы одно из --gpa, --group, --birthdate"
        )
    if not update_student(db, fio, **fields):
        raise ValueError(f'студент с ФИО «{fio}» не найден')
    print("Запись обновлена")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="CRUD-утилита для хранилища студентов")
    parser.add_argument("--db", default=DEFAULT_DB,
                        help="Путь к CSV-хранилищу (по умолчанию data/lab09/students.csv)")
    subparsers = parser.add_subparsers(dest="command")

    add_parser = subparsers.add_parser("add", help="Добавить студента")
    add_parser.add_argument("--fio", required=True, help="ФИО")
    add_parser.add_argument("--birthdate", required=True,
                            help="Дата рождения YYYY-MM-DD")
    add_parser.add_argument("--group", required=True, help="Группа")
    add_parser.add_argument("--gpa", required=True, help="Средний балл")

    list_parser = subparsers.add_parser("list", help="Список студентов")
    list_parser.add_argument("--sort", choices=["fio", "gpa"], default=None,
                             help="Сортировка")

    find_parser = subparsers.add_parser("find", help="Поиск по подстроке ФИО")
    find_parser.add_argument("--q", required=True, help="Подстрока для поиска")

    remove_parser = subparsers.add_parser("remove", help="Удалить по ФИО")
    remove_parser.add_argument("--fio", required=True, help="ФИО")

    update_parser = subparsers.add_parser(
        "update", help="Обновить поля по ФИО")
    update_parser.add_argument("--fio", required=True, help="ФИО")
    update_parser.add_argument("--birthdate", help="Новая дата рождения")
    update_parser.add_argument("--group", help="Новая группа")
    update_parser.add_argument("--gpa", help="Новый средний балл")

    args = parser.parse_args()

    if args.command is None:
        parser.error(
            "нужно указать подкоманду: add, list, find, remove или update")

    try:
        ensure_storage(args.db)
        if args.command == "add":
            cmd_add(args.db, args.fio, args.birthdate, args.group, args.gpa)
        elif args.command == "list":
            cmd_list(args.db, args.sort)
        elif args.command == "find":
            cmd_find(args.db, args.q)
        elif args.command == "remove":
            cmd_remove(args.db, args.fio)
        elif args.command == "update":
            cmd_update(args.db, args.fio, args.gpa, args.group, args.birthdate)
    except (ValueError, KeyError) as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
```

## `команды`
![alt text](../../images/lab09/image1.png)

## `обработка ошибок`
![alt text](../../images/lab09/image2.png)

## `students.csv`
```
fio,birthdate,group,gpa
Иванов Иван,2007-10-10,БИВТ-26-6-1,4.3
Петрова Анна,2006-05-14,БИВТ-26-6-1,4.9
Сидоров Павел,2007-03-02,БИВТ-26-6-2,3.95
```

