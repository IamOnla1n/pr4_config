#!/usr/bin/env python3
"""
Простой скрипт для запуска всех примеров.
"""

import os

def main():
    print("Запуск конвертера...")
    print("=" * 50)
    
    # Создаем простые примеры
    examples = [
        ("network", "Конфигурация сети"),
        ("app", "Конфигурация приложения")
    ]
    
    # Создаем папки
    os.makedirs("examples", exist_ok=True)
    os.makedirs("output", exist_ok=True)
    
    for name, desc in examples:
        # Создаем простой конфигурационный файл
        if name == "network":
            content = """// Конфигурация сети
var hostname := @"router-01";
var ip := @"192.168.1.1";
var ports := { 80, 443, 22 };
var timeout := 30.5;
"""
        else:  # app
            content = """// Конфигурация приложения
var name := @"MyApp";
var version := 1.0;
var debug_mode := false;
var settings := { @"debug", @"logging" };
"""
        
        # Сохраняем файл
        input_file = f"examples/{name}.conf"
        with open(input_file, "w", encoding="utf-8") as f:
            f.write(content)
        
        # Запускаем конвертер
        output_file = f"output/{name}.xml"
        print(f"\nКонвертация: {input_file} -> {output_file}")
        print(f"Описание: {desc}")
        
        # Запускаем напрямую через os.system
        command = f'python config_parser.py -i "{input_file}" -o "{output_file}"'
        result = os.system(command)
        
        # Показываем результат
        if os.path.exists(output_file):
            print(f"✓ Создан: {output_file}")
            with open(output_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()[:8]
                print("Результат (первые 8 строк):")
                for line in lines:
                    print(f"  {line.rstrip()}")
        else:
            print(f"✗ Ошибка при создании {output_file}")
    
    # Дополнительный тест
    print("\n" + "=" * 50)
    print("Дополнительный тест")
    print("=" * 50)
    
    test_content = """// Тест всех типов данных
var integer := 42;
var float_number := 3.14159;
var text := @"Hello World";
var flag_true := true;
var flag_false := false;
var numbers := { 1, 2, 3, 4, 5 };
var empty_array := { };
"""
    
    with open("test_all.conf", "w", encoding="utf-8") as f:
        f.write(test_content)
    
    os.system('python config_parser.py -i test_all.conf -o output/all_test.xml')
    
    if os.path.exists("output/all_test.xml"):
        print("✓ Создан: output/all_test.xml")
        with open("output/all_test.xml", 'r', encoding='utf-8') as f:
            content = f.read()
            print(f"Размер файла: {len(content)} байт")
    
    print("\n" + "=" * 50)
    print("Готово! Проверьте папку 'output' для результатов.")
    print("\nСозданные файлы:")
    for file in os.listdir("output"):
        if file.endswith(".xml"):
            filepath = os.path.join("output", file)
            size = os.path.getsize(filepath)
            print(f"  - {file} ({size} байт)")

if __name__ == "__main__":
    main()