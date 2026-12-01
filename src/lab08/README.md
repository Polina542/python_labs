# ЛР8 – Модель данных без классов: запись Student как словарь, валидация и сериализация

## 1. models.py

```
from datetime import date
import re

STUDENT_FIELDS = ("fio", "birthdate", "group", "gpa")

date_re = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def make_student(fio, birthdate, group, gpa):
    """
    собирает запись, проверив каждое поле
    """
    rec = {
        "fio": fio,
        "birthdate": birthdate,
        "group": group,
        "gpa": gpa,
    }
    validate_student(rec)
    return {
        "fio": fio.strip(),
        "birthdate": birthdate,
        "group": group.strip(),
        "gpa": float(gpa),
    }


def validate_student(rec):
    """
    вся проверка готового словаря
    при ошибке — ValueError
    """
    if not isinstance(rec, dict):
        raise ValueError("запись студента должна быть словарём")

    if set(rec) != set(STUDENT_FIELDS):
        raise ValueError(
            f"ключи записи должны быть ровно {STUDENT_FIELDS}, "
            f"а получено {tuple(rec)}"
        )

    fio = rec["fio"]
    if not isinstance(fio, str) or not fio.strip():
        raise ValueError("fio должен быть непустой строкой")

    group = rec["group"]
    if not isinstance(group, str) or not group.strip():
        raise ValueError("group должна быть непустой строкой")

    birthdate = rec["birthdate"]
    if not isinstance(birthdate, str) or not date_re.match(birthdate.strip()):
        raise ValueError("birthdate должен быть строкой в формате YYYY-MM-DD")
    try:
        b = date.fromisoformat(birthdate)
    except ValueError:
        raise ValueError(f"дата {birthdate!r} не существует")
    if b > date.today():
        raise ValueError("дата рождения не может быть в будущем")

    gpa = rec["gpa"]
    if isinstance(gpa, bool) or not isinstance(gpa, (int, float)):
        raise ValueError(
            f"gpa должен быть числом (int или float), а не {type(gpa).__name__}"
        )
    if not (0 <= gpa <= 5):
        raise ValueError("gpa должен быть в диапазоне от 0 до 5")


def student_age(rec, today=None):
    """
    полных лет на дату today
    """
    if today is None:
        today = date.today()
    b = date.fromisoformat(rec["birthdate"])
    had_birthday = (b.month, b.day) <= (today.month, today.day)
    return today.year - b.year - (0 if had_birthday else 1)


def student_to_dict(rec):
    """
    копия записи для сериализации
    """
    validate_student(rec)
    return dict(rec)


def student_from_dict(d):
    """
    десериализация: взять ровно нужные ключи, привести gpa к float, провалидировать
    """
    if not isinstance(d, dict):
        raise ValueError("нужен словарь")

    missing = [k for k in STUDENT_FIELDS if k not in d]
    if missing:
        raise ValueError(f"в словаре нет ключей: {', '.join(missing)}")

    rec = {k: d[k] for k in STUDENT_FIELDS}
    if isinstance(rec["gpa"], bool):
        raise ValueError("gpa не может быть bool")
    try:
        rec["gpa"] = float(rec["gpa"])
    except (TypeError, ValueError):
        raise ValueError("значение gpa невозможно привести к float")

    validate_student(rec)
    return rec


def format_student(rec):
    """
    вывод вида: Иванов И.И. (БИВТ-26-6-1), 19 лет, GPA 4.30
    """
    parts = rec["fio"].split()
    if len(parts) >= 3:
        n = f"{parts[0]} {parts[1][0]}.{parts[2][0]}."
    elif len(parts) == 2:
        n = f"{parts[0]} {parts[1][0]}."
    else:
        n = rec["fio"].strip()

    age = student_age(rec)

    last_two = age % 100
    if 11 <= last_two <= 14:
        word = "лет"
    elif age % 10 == 1:
        word = "год"
    elif 2 <= age % 10 <= 4:
        word = "года"
    else:
        word = "лет"

    return f"{n} ({rec['group']}), {age} {word}, GPA {rec['gpa']:.2f}"
```


## 2. serialize.py
```
import json
from src.lab08.models import student_to_dict, student_from_dict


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
```

Политика обработки битых записей при чтении — skip: битые записи пропускаются, в конце в stdout печатается отчёт о том, сколько записей пропущено и по какой причине.

## Пример работы models.py:
```
def main():
    s = make_student("Иванов Иван Иванович", "2007-09-20", "БИВТ-26-6-1", 4.3)
    print("make_student:", s)

    validate_student(s)
    print("validate_student: запись валидна (ошибок нет)")

    try:
        validate_student({**s, "gpa": 5.5})
    except ValueError as e:
        print(f"validate_student на битой записи -> ValueError: {e}")

    print(f"student_age на сегодня: {student_age(s)}")
    print("student_age на 2026-09-19(день рождения ещё не наступил):",
          student_age(s, date(2026, 9, 19)))
    print("student_age на 2026-09-20(день рождения наступил):",
          student_age(s, date(2026, 9, 20)))

    rec_copy = student_to_dict(s)
    print("student_to_dict: это копия?", rec_copy is s)

    d = student_from_dict(
        {**rec_copy, "gpa": "4.3", "email": "ivanov@example.com"})
    print("student_from_dict:", d)
    print(f"gpa стал {type(d['gpa']).__name__}, лишний ключ email отброшен:",
          "email" not in d)

    print(f"format_student: {format_student(s)}")


if __name__ == "__main__":
    main()
```

![alt text](../../images/lab08/image1.png)

## Пример работы serialize.py:

```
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
```


![alt text](../../images/lab08/image2.png)



`students_input.json`
```
[
  {
    "fio": "Иванов Иван Иванович",
    "birthdate": "2007-09-20",
    "group": "БИВТ-26-6-1",
    "gpa": 4.3
  },
  {
    "fio": "Петрова Анна Сергеевна",
    "birthdate": "2006-03-14",
    "group": "БИВТ-26-6-1",
    "gpa": 4.85
  },
  {
    "fio": "Сидоров Павел Дмитриевич",
    "birthdate": "2007-01-25",
    "group": "БИВТ-26-6-2",
    "gpa": 3.7
  },
  {
    "fio": "Кузнецова Мария Андреевна",
    "birthdate": "2005-11-02",
    "group": "БИВТ-25-6-3",
    "gpa": 5.0
  },
  {
    "fio": "Смирнов Артём Олегович",
    "birthdate": "2007-06-08",
    "group": "БИВТ-26-6-2",
    "gpa": 3
  }
]
```


`students_output.json`
```
[
  {
    "fio": "Иванов Иван Иванович",
    "birthdate": "2007-09-20",
    "group": "БИВТ-26-6-1",
    "gpa": 4.3
  },
  {
    "fio": "Петрова Анна Сергеевна",
    "birthdate": "2006-03-14",
    "group": "БИВТ-26-6-1",
    "gpa": 4.85
  },
  {
    "fio": "Сидоров Павел Дмитриевич",
    "birthdate": "2007-01-25",
    "group": "БИВТ-26-6-2",
    "gpa": 3.7
  },
  {
    "fio": "Кузнецова Мария Андреевна",
    "birthdate": "2005-11-02",
    "group": "БИВТ-25-6-3",
    "gpa": 5.0
  },
  {
    "fio": "Смирнов Артём Олегович",
    "birthdate": "2007-06-08",
    "group": "БИВТ-26-6-2",
    "gpa": 3.0
  }
]
```


`students_bad.json`
```
[
  {
    "fio": "Иванов Иван Иванович",
    "birthdate": "2007-09-20",
    "group": "БИВТ-26-6-1",
    "gpa": 4.3
  },
  {
    "fio": "Петрова Анна Сергеевна",
    "birthdate": "2003-02-30",
    "group": "БИВТ-26-6-1",
    "gpa": 4.85
  },
  {
    "fio": "Сидоров Павел Дмитриевич",
    "birthdate": "2005/01/25",
    "group": "БИВТ-26-6-2",
    "gpa": 3.7
  },
  {
    "fio": "Кузнецова Мария Андреевна",
    "birthdate": "2005-11-02",
    "group": "БИВТ-25-6-3",
    "gpa": 5.5
  },
  {
    "fio": "Смирнов Артём Олегович",
    "birthdate": "2007-06-08",
    "group": "БИВТ-26-6-2",
    "gpa": "четыре"
  },
  {
    "fio": "   ",
    "birthdate": "2006-04-11",
    "group": "БИВТ-26-6-1",
    "gpa": 4.0
  },
  {
    "fio": "Васильева Екатерина Львовна",
    "birthdate": "2006-04-11",
    "group": "",
    "gpa": 4.0
  },
  {
    "fio": "Морозов Даниил Игоревич",
    "birthdate": "2027-06-15",
    "group": "БИВТ-26-6-1",
    "gpa": 3.9
  },
  {
    "fio": "Зайцев Илья Романович",
    "birthdate": "2007-03-30",
    "group": "БИВТ-26-6-2",
    "gpa": 4.2,
    "email": "zaytsev@example.com"
  },
  {
    "fio": "Соколова Дарья Максимовна",
    "birthdate": "2006-12-05",
    "group": "БИВТ-25-6-3"
  }
]
```


`students_bad_output.json`
```
[
  {
    "fio": "Иванов Иван Иванович",
    "birthdate": "2007-09-20",
    "group": "БИВТ-26-6-1",
    "gpa": 4.3
  },
  {
    "fio": "Зайцев Илья Романович",
    "birthdate": "2007-03-30",
    "group": "БИВТ-26-6-2",
    "gpa": 4.2
  }
]
```