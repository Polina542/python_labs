import json
from src.lab08.models import student_to_dict, student_from_dict, format_student


def students_to_json(students, path):
    """
    сохранить список записей в JSON
    каждая запись прогоняется через student_to_dict
    """
    data = [student_to_dict(s) for s in students]
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def students_from_json(path):
    """
    прочитать JSON-массив и вернуть список провалидированных записей

    битые записи пропускаются (политика skip): в конце в stdout
    печатается отчёт: сколько записей пропущено, номер каждой пропущенной записи и причина
    """
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError(
            "в JSON должен лежать массив записей, а не другой тип")

    students = []
    skipped = []
    for i, item in enumerate(data):
        try:
            students.append(student_from_dict(item))
        except (ValueError, TypeError) as e:
            skipped.append((i, str(e)))

    if skipped:
        print(f"Пропущено битых записей: {len(skipped)} из {len(data)}")
        for i, reason in skipped:
            print(f"запись №{i}: {reason}")

    return students


def main():
    good = "data/lab08/students_input.json"
    bad = "data/lab08/students_bad.json"
    good_out = "data/lab08/students_output.json"
    bad_out = "data/lab08/students_bad_output.json"

    students = students_from_json(good)
    print(f"Загружено валидных записей: {len(students)}")
    for s in students:
        print(format_student(s))
    students_to_json(students, good_out)
    print(f"Результат сохранён в {good_out}")

    students = students_from_json(bad)
    print(f"Загружено валидных записей: {len(students)}")
    for s in students:
        print(format_student(s))
    students_to_json(students, bad_out)
    print(f"Результат сохранён в {bad_out}")


if __name__ == "__main__":
    main()
