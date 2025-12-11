#!/usr/bin/env python3
"""
Все тесты в одном файле.
"""

import unittest
import sys
import os

# Добавляем путь к основному модулю
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from config_parser import Lexer, Parser, Evaluator, XMLTransformer

class TestLexer(unittest.TestCase):
    def test_basic_tokens(self):
        source = "var x := 10;"
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        # Отфильтруем токены
        filtered = [t for t in tokens if t.type not in ['NEWLINE', 'EOF']]
        token_types = [t.type for t in filtered]
        
        # Должно быть: VAR, IDENTIFIER, ASSIGN, NUMBER, SEMICOLON
        self.assertEqual(token_types, ['VAR', 'IDENTIFIER', 'ASSIGN', 'NUMBER', 'SEMICOLON'])
    
    def test_strings(self):
        source = '@"Hello" @"World";'
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        strings = [t for t in tokens if t.type == 'STRING']
        self.assertEqual(len(strings), 2)
        self.assertEqual(strings[0].value, 'Hello')
        self.assertEqual(strings[1].value, 'World')
        self.assertEqual(len(lexer.errors), 0)
    
    def test_comments(self):
        source = """// Комментарий
var x := 10;"""
        
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        self.assertEqual(len(lexer.errors), 0)
        
        # Должен быть токен var
        var_tokens = [t for t in tokens if t.type == 'VAR']
        self.assertEqual(len(var_tokens), 1)
    
    def test_numbers(self):
        source = "123 45.6 -7 +8.9"
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        numbers = [t for t in tokens if t.type == 'NUMBER']
        self.assertEqual(len(numbers), 4)
        self.assertEqual(numbers[0].value, '123')
        self.assertEqual(numbers[1].value, '45.6')

class TestParser(unittest.TestCase):
    def test_simple_declaration(self):
        source = "var x := 10;"
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        parser = Parser(tokens)
        ast = parser.parse()
        
        self.assertEqual(len(parser.errors), 0)
        self.assertEqual(ast.type, 'Program')
        self.assertEqual(len(ast.children), 1)
        
        decl = ast.children[0]
        self.assertEqual(decl.type, 'Declaration')
        self.assertEqual(decl.children[0].value, 'x')
        self.assertEqual(decl.children[1].value, '10')
    
    def test_array_declaration(self):
        source = "var arr := { 1, 2, 3 };"
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        parser = Parser(tokens)
        ast = parser.parse()
        
        self.assertEqual(len(parser.errors), 0)
        self.assertEqual(len(ast.children), 1)
        
        array_node = ast.children[0].children[1]
        self.assertEqual(array_node.type, 'Array')
        self.assertEqual(len(array_node.children), 3)
    
    def test_constant_reference(self):
        source = "var x := ^y;"
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        parser = Parser(tokens)
        ast = parser.parse()
        
        self.assertEqual(len(parser.errors), 0)
        
        ref_node = ast.children[0].children[1]
        self.assertEqual(ref_node.type, 'ConstantRef')
        self.assertEqual(ref_node.children[0].value, 'y')

class TestEvaluator(unittest.TestCase):
    def test_basic_evaluation(self):
        source = """
        var x := 10;
        var y := ^x;
        """
        
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        parser = Parser(tokens)
        ast = parser.parse()
        
        evaluator = Evaluator()
        result = evaluator.evaluate(ast)
        
        self.assertEqual(result.type, 'Program')
        self.assertEqual(len(result.children), 2)
    
    def test_array_evaluation(self):
        source = """
        var arr := { 1, 2, 3 };
        """
        
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        parser = Parser(tokens)
        ast = parser.parse()
        
        evaluator = Evaluator()
        result = evaluator.evaluate(ast)
        
        self.assertEqual(result.type, 'Program')

class TestIntegration(unittest.TestCase):
    def test_full_pipeline(self):
        source = """var app_name := @"TestApp";
var version := 1.0;
var ports := { 80, 443 };"""
        
        # Лексический анализ
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        self.assertEqual(len(lexer.errors), 0)
        
        # Синтаксический анализ
        parser = Parser(tokens)
        ast = parser.parse()
        self.assertEqual(len(parser.errors), 0)
        
        # Вычисление
        evaluator = Evaluator()
        evaluated_ast = evaluator.evaluate(ast)
        
        # Преобразование в XML
        transformer = XMLTransformer()
        xml_output = transformer.transform(evaluated_ast)
        
        # Проверяем что XML содержит ожидаемые элементы
        self.assertIn('app_name', xml_output)
        self.assertIn('TestApp', xml_output)
        self.assertIn('<array>', xml_output)

def run_all_tests():
    """Запускает все тесты."""
    print("Запуск всех тестов...")
    print("=" * 60)
    
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Добавляем тесты
    suite.addTests(loader.loadTestsFromTestCase(TestLexer))
    suite.addTests(loader.loadTestsFromTestCase(TestParser))
    suite.addTests(loader.loadTestsFromTestCase(TestEvaluator))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))
    
    # Запускаем тесты
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    print("=" * 60)
    if result.wasSuccessful():
        print("SUCCESS: ВСЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО")
        return 0
    else:
        print("FAILED: НЕКОТОРЫЕ ТЕСТЫ НЕ ПРОЙДЕНЫ")
        return 1

if __name__ == "__main__":
    sys.exit(run_all_tests())