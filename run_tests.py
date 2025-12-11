#!/usr/bin/env python3
"""
Скрипт для тестирования всех конструкций языка.
"""

import os
import subprocess
import sys

def create_test_files():
    """Создает тестовые файлы для всех конструкций языка."""
    
    tests = {
        "test_basic.conf": """// Базовые тесты
var integer := 42;
var float := 3.14159;
var string := @"Hello World";
var bool := true;
""",
        
        "test_arrays.conf": """// Тесты массивов
var empty_array := { };
var numbers := { 1, 2, 3, 4, 5 };
var strings := { @"one", @"two", @"three" };
var mixed := { 1, @"two", 3.0, true };
""",
        
        "test_strings.conf": """// Тесты строк
var simple := @"Простая строка";
var with_escape := @"Строка с \\"кавычками\\"";
var multiline := @"Многострочная
строка с
переносами";
""",
        
        "test_comments.conf": """// Тест однострочных комментариев
var x := 10; // комментарий в конце строки

#[
  Многострочный
  комментарий
  с несколькими строками
]#

var y := 20; // еще комментарий
""",
        
        "test_constants.conf": """// Тест константных выражений
var a := 10;
var b := 20;
var sum := ^(a + b);
var product := ^(a * b);
""",
        
        "test_nested.conf": """// Тест вложенных конструкций
var config := {
    { @"server1", 8080, true },
    { @"server2", 443, false },
    { @"server3", 80, true }
};
"""
    }
    
    # Создаем папку tests если ее нет
    os.makedirs("tests", exist_ok=True)
    os.makedirs("test_output", exist_ok=True)
    
    # Создаем тестовые файлы
    for filename, content in tests.items():
        with open(f"tests/{filename}", "w", encoding="utf-8") as f:
            f.write(content)
        print(f"✓ Создан: tests/{filename}")
    
    print(f"\nСоздано {len(tests)} тестовых файлов.")

def run_test(test_file):
    """Запускает тест."""
    input_file = f"tests/{test_file}"
    output_file = f"test_output/{test_file.replace('.conf', '.xml')}"
    
    print(f"\nТест: {test_file}")
    print("-" * 40)
    
    if not os.path.exists(input_file):
        print(f"✗ Файл не найден: {input_file}")
        return False
    
    result = subprocess.run([
        sys.executable, "config_parser.py",
        "-i", input_file,
        "-o", output_file
    ], capture_output=True, text=True, encoding='utf-8')
    
    if result.returncode == 0:
        print(f"✓ Успешно: {output_file}")
        return True
    else:
        print(f"✗ Ошибка:")
        print(result.stdout)
        if result.stderr:
            print("Ошибки:", result.stderr)
        return False

def main():
    """Основная функция."""
    print("=" * 60)
    print("ТЕСТИРОВАНИЕ КОНСТРУКЦИЙ ЯЗЫКА")
    print("=" * 60)
    
    # Создаем тестовые файлы
    create_test_files()
    
    # Список тестов
    test_files = [
        "test_basic.conf",
        "test_arrays.conf", 
        "test_strings.conf",
        "test_comments.conf",
        "test_constants.conf",
        "test_nested.conf"
    ]
    
    # Запускаем тесты
    passed = 0
    failed = 0
    
    for test_file in test_files:
        if run_test(test_file):
            passed += 1
        else:
            failed += 1
    
    # Итоги
    print(f"\n{'='*60}")
    print("РЕЗУЛЬТАТЫ ТЕСТИРОВАНИЯ:")
    print(f"{'='*60}")
    print(f"Всего тестов: {len(test_files)}")
    print(f"Пройдено: {passed}")
    print(f"Не пройдено: {failed}")
    
    if failed == 0:
        print("\n✓ ВСЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО!")
        print("\nВсе конструкции языка поддерживаются:")
        print("  - Числа (целые и дробные)")
        print("  - Строки (включая escape-последовательности)")
        print("  - Массивы (включая вложенные)")
        print("  - Комментарии (однострочные и многострочные)")
        print("  - Константные выражения")
    else:
        print(f"\n✗ НЕ ВСЕ ТЕСТЫ ПРОЙДЕНЫ")
    
    return 0 if failed == 0 else 1

if __name__ == "__main__":
    sys.exit(main())