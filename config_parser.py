#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Конвертер учебного конфигурационного языка в XML.
Вариант №15
"""

import sys
import argparse
import xml.etree.ElementTree as ET
from xml.dom import minidom

# ==================== УПРОЩЕННЫЙ ЛЕКСИЧЕСКИЙ АНАЛИЗАТОР ====================

def tokenize(source):
    """Простой лексический анализатор."""
    tokens = []
    i = 0
    line = 1
    col = 1
    
    while i < len(source):
        char = source[i]
        
        # Пропуск пробелов
        if char in ' \t\r':
            i += 1
            col += 1
        
        # Новая строка
        elif char == '\n':
            tokens.append(('NEWLINE', '\n', line, col))
            i += 1
            line += 1
            col = 1
        
        # Однострочный комментарий
        elif i + 1 < len(source) and char == '/' and source[i+1] == '/':
            i += 2
            col += 2
            while i < len(source) and source[i] != '\n':
                i += 1
                col += 1
        
        # Многострочный комментарий
        elif i + 1 < len(source) and char == '#' and source[i+1] == '[':
            i += 2
            col += 2
            while i + 1 < len(source) and not (source[i] == ']' and source[i+1] == '#'):
                if source[i] == '\n':
                    line += 1
                    col = 1
                i += 1
                col += 1
            if i + 1 < len(source):
                i += 2
                col += 2
        
        # Строка @"
        elif i + 1 < len(source) and char == '@' and source[i+1] == '"':
            start = i
            i += 2
            col += 2
            while i < len(source) and source[i] != '"':
                if source[i] == '\n':
                    line += 1
                    col = 1
                i += 1
                col += 1
            if i < len(source):
                value = source[start+2:i]
                tokens.append(('STRING', value, line, col))
                i += 1
                col += 1
            else:
                print(f"ERROR: Незакрытая строка в строке {line}")
                return []
        
        # Оператор :=
        elif i + 1 < len(source) and char == ':' and source[i+1] == '=':
            tokens.append(('ASSIGN', ':=', line, col))
            i += 2
            col += 2
        
        # Одиночные символы
        elif char == ';':
            tokens.append(('SEMICOLON', ';', line, col))
            i += 1
            col += 1
        elif char == ',':
            tokens.append(('COMMA', ',', line, col))
            i += 1
            col += 1
        elif char == '{':
            tokens.append(('LBRACE', '{', line, col))
            i += 1
            col += 1
        elif char == '}':
            tokens.append(('RBRACE', '}', line, col))
            i += 1
            col += 1
        elif char == '(':
            tokens.append(('LPAREN', '(', line, col))
            i += 1
            col += 1
        elif char == ')':
            tokens.append(('RPAREN', ')', line, col))
            i += 1
            col += 1
        elif char == '^':
            tokens.append(('CARET', '^', line, col))
            i += 1
            col += 1
        
        # Числа
        elif char.isdigit() or (char in '+-' and i + 1 < len(source) and source[i+1].isdigit()):
            start = i
            if char in '+-':
                i += 1
                col += 1
            while i < len(source) and (source[i].isdigit() or source[i] == '.'):
                i += 1
                col += 1
            tokens.append(('NUMBER', source[start:i], line, col-(i-start)))
        
        # Идентификаторы и ключевые слова
        elif char.isalpha() or char == '_':
            start = i
            while i < len(source) and (source[i].isalnum() or source[i] == '_'):
                i += 1
                col += 1
            ident = source[start:i]
            
            # Ключевые слова
            if ident.lower() == 'var':
                tokens.append(('VAR', ident, line, col-(i-start)))
            elif ident.lower() == 'true':
                tokens.append(('BOOLEAN', 'true', line, col-(i-start)))
            elif ident.lower() == 'false':
                tokens.append(('BOOLEAN', 'false', line, col-(i-start)))
            else:
                tokens.append(('IDENTIFIER', ident, line, col-(i-start)))
        
        else:
            print(f"ERROR: Неизвестный символ '{char}' в строке {line}, столбец {col}")
            i += 1
            col += 1
    
    tokens.append(('EOF', '', line, col))
    return tokens

# ==================== УПРОЩЕННЫЙ ПАРСЕР ====================

class Node:
    def __init__(self, type, children=None, value=None):
        self.type = type
        self.children = children or []
        self.value = value
    
    def __str__(self):
        if self.value:
            return f"{self.type}({self.value})"
        return f"{self.type}[{len(self.children)}]"

def parse(tokens):
    """Простой парсер."""
    # Фильтруем NEWLINE токены
    filtered_tokens = [t for t in tokens if t[0] != 'NEWLINE']
    pos = 0
    errors = []
    declarations = []
    
    def current():
        return filtered_tokens[pos] if pos < len(filtered_tokens) else ('EOF', '', 0, 0)
    
    def match(*types):
        nonlocal pos
        if pos < len(filtered_tokens) and current()[0] in types:
            token = current()
            pos += 1
            return token
        return None
    
    def parse_value():
        if match('NUMBER'):
            token = filtered_tokens[pos-1]
            return Node('Number', value=token[1])
        elif match('STRING'):
            token = filtered_tokens[pos-1]
            return Node('String', value=token[1])
        elif match('BOOLEAN'):
            token = filtered_tokens[pos-1]
            return Node('Boolean', value=token[1])
        elif match('LBRACE'):
            return parse_array()
        elif match('CARET'):
            return parse_constant_ref()
        elif match('LPAREN'):
            value = parse_value()
            if match('RPAREN'):
                return value
            else:
                errors.append(f"Ожидается ')', получено {current()[1]}")
                return None
        else:
            errors.append(f"Ожидается значение, получено {current()[1]}")
            return None
    
    def parse_array():
        elements = []
        
        # Проверяем пустой массив
        if match('RBRACE'):
            return Node('Array', elements)
        
        # Парсим элементы массива
        while True:
            value = parse_value()
            if value:
                elements.append(value)
            
            # Проверяем разделитель или конец
            if match('RBRACE'):
                break
            elif not match('COMMA'):
                errors.append(f"Ожидается ',' или '}}', получено {current()[1]}")
                break
        
        return Node('Array', elements)
    
    def parse_constant_ref():
        if match('LPAREN'):
            value = parse_value()
            if match('RPAREN'):
                return Node('ConstantRef', [value])
            else:
                errors.append("Ожидается ')'")
                return Node('ConstantRef', [])
        else:
            token = match('IDENTIFIER')
            if token:
                return Node('ConstantRef', [Node('Identifier', value=token[1])])
            else:
                errors.append(f"Ожидается имя константы, получено {current()[1]}")
                return Node('ConstantRef', [])
    
    # Основной цикл парсинга
    while pos < len(filtered_tokens) and current()[0] != 'EOF':
        # Пытаемся найти объявление var
        if match('VAR'):
            # Должен быть идентификатор
            token = match('IDENTIFIER')
            if token:
                name_node = Node('Identifier', value=token[1])
                
                # Должен быть :=
                if match('ASSIGN'):
                    # Парсим значение
                    value_node = parse_value()
                    if value_node:
                        # Должна быть точка с запятой
                        if match('SEMICOLON'):
                            decl_node = Node('Declaration', [name_node, value_node])
                            declarations.append(decl_node)
                        else:
                            errors.append(f"Ожидается ';', получено {current()[1]}")
                    else:
                        errors.append("Не удалось распарсить значение")
                else:
                    errors.append(f"Ожидается ':=', получено {current()[1]}")
            else:
                errors.append(f"Ожидается имя константы, получено {current()[1]}")
        else:
            # Пропускаем токен
            errors.append(f"Неожиданный токен {current()[1]}")
            pos += 1
    
    if errors:
        print("\nОшибки синтаксического анализа:")
        for error in errors:
            print(f"  {error}")
        return None
    
    return Node('Program', declarations)

# ==================== ВЫЧИСЛИТЕЛЬ КОНСТАНТ ====================

def evaluate_constants(ast):
    """Вычисляет константные выражения (упрощенная версия)."""
    if ast.type != 'Program':
        return ast
    
    # Собираем константы в словарь
    constants = {}
    for decl in ast.children:
        if decl.type == 'Declaration':
            name = decl.children[0].value
            constants[name] = decl.children[1]
    
    # Для простоты оставляем как есть (в реальной реализации нужно вычислять выражения)
    return ast

# ==================== ПРЕОБРАЗОВАТЕЛЬ В XML ====================

def to_xml(ast):
    """Преобразует AST в XML."""
    root = ET.Element("configuration")
    
    if ast.type == 'Program':
        for decl in ast.children:
            if decl.type == 'Declaration':
                const_elem = ET.SubElement(root, "constant")
                
                # Имя
                name_elem = ET.SubElement(const_elem, "name")
                name_elem.text = decl.children[0].value
                
                # Значение
                value_elem = ET.SubElement(const_elem, "value")
                add_value_to_xml(decl.children[1], value_elem)
    
    # Форматируем XML
    rough_string = ET.tostring(root, 'utf-8')
    reparsed = minidom.parseString(rough_string)
    return reparsed.toprettyxml(indent="  ")

def add_value_to_xml(node, parent_elem):
    """Добавляет значение в XML элемент."""
    if node.type == 'Number':
        elem = ET.SubElement(parent_elem, "number")
        elem.text = node.value
    elif node.type == 'String':
        elem = ET.SubElement(parent_elem, "string")
        elem.text = node.value
    elif node.type == 'Boolean':
        elem = ET.SubElement(parent_elem, "boolean")
        elem.text = node.value
    elif node.type == 'Array':
        elem = ET.SubElement(parent_elem, "array")
        for child in node.children:
            add_value_to_xml(child, elem)
    elif node.type == 'ConstantRef':
        elem = ET.SubElement(parent_elem, "constant_ref")
        if node.children:
            ref_node = node.children[0]
            if ref_node.type == 'Identifier':
                elem.text = f"^{ref_node.value}"
            else:
                add_value_to_xml(ref_node, elem)
    else:
        elem = ET.SubElement(parent_elem, "unknown")
        elem.set("type", node.type)

# ==================== ГЛАВНАЯ ФУНКЦИЯ ====================

def main():
    """Главная функция программы."""
    parser = argparse.ArgumentParser(
        description='Конвертер учебного конфигурационного языка в XML'
    )
    parser.add_argument('-i', '--input', required=True, help='Входной файл')
    parser.add_argument('-o', '--output', required=True, help='Выходной XML файл')
    
    args = parser.parse_args()
    
    try:
        # Чтение файла
        with open(args.input, 'r', encoding='utf-8') as f:
            source = f.read()
        
        print(f"Чтение файла: {args.input}")
        
        # Лексический анализ
        print("Лексический анализ...")
        tokens = tokenize(source)
        
        if not tokens:
            print("ERROR: Лексический анализ не удался")
            return 1
        
        # Синтаксический анализ
        print("Синтаксический анализ...")
        ast = parse(tokens)
        
        if ast is None:
            print("ERROR: Синтаксический анализ не удался")
            return 1
        
        print(f"Успешно распаршено объявлений: {len(ast.children)}")
        
        # Вычисление констант
        print("Вычисление констант...")
        evaluated_ast = evaluate_constants(ast)
        
        # Преобразование в XML
        print("Преобразование в XML...")
        xml_output = to_xml(evaluated_ast)
        
        # Запись результата
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(xml_output)
        
        print(f"\nSUCCESS: Создан файл: {args.output}")
        
        # Показать результат
        print("\nРезультат:")
        print(xml_output[:1000] + "..." if len(xml_output) > 1000 else xml_output)
        
        return 0
        
    except FileNotFoundError:
        print(f"ERROR: Файл не найден: {args.input}")
        return 1
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())