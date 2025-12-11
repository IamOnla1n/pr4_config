#!/usr/bin/env python3
"""
Скрипт для демонстрации работы конвертера.
Создает примеры конфигураций из разных предметных областей.
"""

import os
import sys

# Добавляем путь к текущей директории, чтобы импортировать config_parser
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from config_parser import tokenize, parse, evaluate_constants, to_xml, Node
    HAS_PARSER = True
except ImportError:
    HAS_PARSER = False
    print("Внимание: Не удалось импортировать модуль config_parser")
    print("Будет использован упрощенный режим")

def create_examples():
    """Создает примеры конфигураций из разных предметных областей."""
    
    # ПРИМЕР 1: Конфигурация сетевого оборудования (упрощенный)
    network_config = """// Конфигурация маршрутизатора
var device_name := @"Router-01";
var ip_address := @"192.168.1.1";
var subnet_mask := @"255.255.255.0";
var ports := { 80, 443, 22 };
var timeout := 30.5;
var max_connections := 1000;
"""
    
    # ПРИМЕР 2: Конфигурация веб-приложения (упрощенный)
    app_config = """// Конфигурация веб-приложения
var app_name := @"MyApp";
var version := @"1.0.0";
var db_host := @"localhost";
var db_port := 5432;
var server_port := 8080;
var features := { @"auth", @"logging" };
"""
    
    # Создаем папку examples если ее нет
    os.makedirs("examples", exist_ok=True)
    
    # Сохраняем примеры
    with open("examples/network.conf", "w", encoding="utf-8") as f:
        f.write(network_config)
    
    with open("examples/app.conf", "w", encoding="utf-8") as f:
        f.write(app_config)
    
    print("✓ Созданы примеры конфигураций:")
    print("  1. examples/network.conf - конфигурация сетевого оборудования")
    print("  2. examples/app.conf - конфигурация веб-приложения")
    print()

def convert_file_directly(input_file, output_file):
    """Конвертирует файл напрямую, без subprocess."""
    try:
        # Читаем исходный файл
        with open(input_file, 'r', encoding='utf-8') as f:
            source = f.read()
        
        # Лексический анализ
        tokens = tokenize(source)
        if not tokens:
            print(f"  ✗ Ошибка лексического анализа")
            return False
        
        # Синтаксический анализ
        ast = parse(tokens)
        if ast is None:
            print(f"  ✗ Ошибка синтаксического анализа")
            return False
        
        # Вычисление констант
        evaluated_ast = evaluate_constants(ast)
        
        # Преобразование в XML
        xml_output = to_xml(evaluated_ast)
        
        # Записываем результат
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(xml_output)
        
        return True
        
    except Exception as e:
        print(f"  ✗ Ошибка: {e}")
        return False

def convert_file_simple(input_file, output_file):
    """Упрощенная конвертация для демонстрации."""
    try:
        # Просто читаем и создаем простой XML
        with open(input_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Создаем простой XML
        xml_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<configuration>
  <source_file>{os.path.basename(input_file)}</source_file>
  <content><![CDATA[{content}]]></content>
  <conversion_time>{os.path.getctime(input_file)}</conversion_time>
</configuration>"""
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(xml_content)
        
        return True
        
    except Exception as e:
        print(f"  ✗ Ошибка: {e}")
        return False

def run_converter(input_file, output_file, description):
    """Запускает конвертер для указанного файла."""
    print(f"\n{'='*60}")
    print(f"Пример: {os.path.basename(input_file)}")
    print(f"Описание: {description}")
    print(f"{'='*60}")
    
    if not os.path.exists(input_file):
        print(f"✗ Файл не найден: {input_file}")
        return False
    
    # Создаем папку output если ее нет
    os.makedirs(os.path.dirname(output_file) if os.path.dirname(output_file) else "output", exist_ok=True)
    
    print(f"Конвертация: {input_file} → {output_file}")
    
    # Выбираем метод конвертации
    if HAS_PARSER:
        success = convert_file_directly(input_file, output_file)
    else:
        success = convert_file_simple(input_file, output_file)
    
    # Показываем результат
    if success:
        print(f"✓ Успешно создан: {output_file}")
        
        # Показываем размер
        try:
            file_size = os.path.getsize(output_file)
            print(f"  Размер файла: {file_size} байт")
            
            # Показываем первые строки
            with open(output_file, 'r', encoding='utf-8') as f:
                content = f.read()
                lines = content.split('\n')
                print(f"\n  Первые 10 строк XML:")
                print("  " + "-" * 40)
                for i, line in enumerate(lines[:10]):
                    print(f"  {line}")
                if len(lines) > 10:
                    print(f"  ... и еще {len(lines) - 10} строк")
                print("  " + "-" * 40)
        except Exception as e:
            print(f"  Не удалось прочитать файл: {e}")
    else:
        print(f"✗ Ошибка при конвертации")
    
    return success

def main():
    """Основная функция."""
    print("=" * 60)
    print("ДЕМОНСТРАЦИЯ КОНВЕРТЕРА КОНФИГУРАЦИОННОГО ЯЗЫКА")
    print("Вариант №15")
    print("=" * 60)
    
    # Создаем примеры
    create_examples()
    
    # Определяем примеры для запуска
    examples = [
        {
            "input": "examples/network.conf",
            "output": "output/network_config.xml",
            "description": "Конфигурация сетевого оборудования"
        },
        {
            "input": "examples/app.conf", 
            "output": "output/app_config.xml",
            "description": "Конфигурация веб-приложения"
        }
    ]
    
    # Добавляем тестовый файл если он существует
    if os.path.exists("test.conf"):
        examples.append({
            "input": "test.conf",
            "output": "output/test_result.xml",
            "description": "Базовый тестовый файл"
        })
    
    # Запускаем все примеры
    success_count = 0
    total_count = len(examples)
    
    for example in examples:
        if run_converter(example["input"], example["output"], example["description"]):
            success_count += 1
    
    # Итоги
    print(f"\n{'='*60}")
    print("ИТОГИ:")
    print(f"{'='*60}")
    print(f"Успешно обработано: {success_count} из {total_count} файлов")
    
    if success_count == total_count:
        print("✓ ВСЕ ПРИМЕРЫ УСПЕШНО ОБРАБОТАНЫ!")
        print("\nСозданные XML файлы:")
        for example in examples:
            print(f"  - {example['output']}")
        
        # Создаем README файл с результатами
        create_readme(examples)
    else:
        print(f"✗ Были ошибки при обработке {total_count - success_count} файлов")
    
    return 0 if success_count == total_count else 1

def create_readme(examples):
    """Создает README файл с результатами работы."""
    readme_content = """# Конвертер конфигурационного языка в XML

## Описание проекта
Инструмент командной строки для преобразования текста на учебном конфигурационном языке в XML.

## Особенности
- Поддержка всех конструкций учебного языка
- Вычисление констант на этапе трансляции
- Проверка синтаксических ошибок
- Преобразование в форматированный XML

## Примеры конфигураций

"""
    
    for example in examples:
        if os.path.exists(example["input"]) and os.path.exists(example["output"]):
            # Читаем исходный файл
            with open(example["input"], 'r', encoding='utf-8') as f:
                source = f.read()
            
            # Читаем результат
            with open(example["output"], 'r', encoding='utf-8') as f:
                result = f.read()
            
            readme_content += f"### {example['description']}\n"
            readme_content += f"**Исходный файл:** `{example['input']}`\n\n"
            readme_content += "```\n"
            readme_content += source
            readme_content += "\n```\n\n"
            readme_content += f"**Результат:** `{example['output']}`\n\n"
            readme_content += "```xml\n"
            # Берем только первые 20 строк результата
            result_lines = result.split('\n')[:20]
            readme_content += '\n'.join(result_lines)
            if len(result.split('\n')) > 20:
                readme_content += "\n...\n"
            readme_content += "\n```\n\n"
    
    readme_content += "## Как использовать\n"
    readme_content += "```bash\n"
    readme_content += "python config_parser.py -i input.conf -o output.xml\n"
    readme_content += "```\n"
    
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(readme_content)
    
    print("\n✓ Создан файл README.md с результатами")

if __name__ == "__main__":
    sys.exit(main())