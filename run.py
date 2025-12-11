#!/usr/bin/env python3
"""
Скрипт для запуска тестов и демонстрации.
"""

import os
import subprocess
import sys

def run_example(name, input_file, description):
    """Запускает пример конфигурации."""
    print(f"\n{'='*60}")
    print(f"Пример: {name}")
    print(f"Описание: {description}")
    print(f"{'='*60}")
    
    output_file = f"output_{name}.xml"
    
    # Создаем папку для выходных файлов
    os.makedirs("output", exist_ok=True)
    output_file = os.path.join("output", f"{name}.xml")
    
    # Запуск парсера
    result = subprocess.run([
        sys.executable, 'config_parser.py',
        '-i', input_file,
        '-o', output_file
    ], capture_output=True, text=True, encoding='utf-8')
    
    print(result.stdout)
    if result.stderr:
        print("Ошибки:", result.stderr)
    
    if os.path.exists(output_file):
        print(f"\nСоздан файл: {output_file}")
        # Показать содержимое
        try:
            with open(output_file, 'r', encoding='utf-8') as f:
                content = f.read()
                print("\nСодержимое XML (первые 20 строк):")
                lines = content.split('\n')[:20]
                for line in lines:
                    print(line)
        except:
            print("Не удалось прочитать файл")
    
    return result.returncode == 0

def main():
    """Основная функция."""
    print("="*60)
    print("Конвертер учебного конфигурационного языка в XML")
    print("Вариант №15")
    print("="*60)
    
    # Создаем папку для примеров если нет
    os.makedirs("examples", exist_ok=True)
    
    # Создаем примеры конфигураций
    create_example_files()
    
    # Запускаем примеры
    print("\n" + "="*60)
    print("ЗАПУСК ПРИМЕРОВ")
    print("="*60)
    
    examples = [
        ("network", "examples/network.conf", "Конфигурация сетевого оборудования"),
        ("app", "examples/app.conf", "Конфигурация веб-приложения"),
        ("test", "test.conf", "Базовый тестовый файл")
    ]
    
    all_passed = True
    for name, input_file, description in examples:
        if os.path.exists(input_file):
            print(f"\n>>> Обработка {input_file}...")
            passed = run_example(name, input_file, description)
            if not passed:
                all_passed = False
                print(f"FAILED: {input_file}")
        else:
            print(f"ERROR: Файл не найден: {input_file}")
            all_passed = False
    
    # Запуск тестов
    print("\n" + "="*60)
    print("ЗАПУСК ТЕСТОВ")
    print("="*60)
    
    if os.path.exists("tests/test_all.py"):
        result = subprocess.run([sys.executable, "tests/test_all.py"], 
                               capture_output=True, text=True, encoding='utf-8')
        print(result.stdout)
        if result.stderr:
            print("Ошибки тестов:", result.stderr)
        if result.returncode != 0:
            all_passed = False
    
    if all_passed:
        print("\n" + "="*60)
        print("SUCCESS: ВСЕ ТЕСТЫ И ПРИМЕРЫ УСПЕШНО ВЫПОЛНЕНЫ")
        print("="*60)
    else:
        print("\n" + "="*60)
        print("FAILED: НЕКОТОРЫЕ ТЕСТЫ НЕ ПРОЙДЕНЫ")
        print("="*60)
    
    return 0 if all_passed else 1

def create_example_files():
    """Создает примеры конфигурационных файлов."""
    
    # Пример 1: Конфигурация сети (УПРОЩЕННЫЙ!)
    network_config = """// Конфигурация сетевого оборудования
var device_name := @"Router-01";
var ip_address := @"192.168.1.1";
var subnet_mask := @"255.255.255.0";
var dns_servers := { @"8.8.8.8", @"8.8.4.4" };
var ports := { 80, 443, 22, 3389 };
var timeout := 30.5;
var max_connections := 1000;
"""
    
    # Пример 2: Конфигурация приложения (УПРОЩЕННЫЙ!)
    app_config = """// Конфигурация веб-приложения
var app_name := @"MyApplication";
var version := @"1.2.0";
var debug_mode := 0;
var db_host := @"localhost";
var db_port := 5432;
var db_name := @"app_database";
var server_port := 8080;
var max_file_size := 5242880;
var allowed_extensions := { @"jpg", @"png", @"pdf" };
"""
    
    # Простой тестовый файл
    test_config = """// Тестовый конфигурационный файл
var integer := 42;
var float := 3.14159;
var string := @"Hello World";
var numbers := { 1, 2, 3, 4, 5 };
"""
    
    # Создаем файлы
    with open("examples/network.conf", "w", encoding="utf-8") as f:
        f.write(network_config)
    
    with open("examples/app.conf", "w", encoding="utf-8") as f:
        f.write(app_config)
    
    with open("test.conf", "w", encoding="utf-8") as f:
        f.write(test_config)
    
    print("Созданы примеры конфигурационных файлов")

if __name__ == "__main__":
    sys.exit(main())