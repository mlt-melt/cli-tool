from lark import Lark, Transformer, v_args
import os


class ParseError(Exception):
    """Исключение для синтаксических ошибок"""
    pass


class ConfigTransformer(Transformer):
    """Трансформер для преобразования дерева парсинга в Python-структуры"""
    
    def __init__(self):
        self.variables = {}
    
    @v_args(inline=True)
    def number(self, token):
        return int(token)
    
    @v_args(inline=True)
    def string(self, token):
        # Lark ESCAPED_STRING обрабатывает экранирования
        s = str(token)
        # Убрать кавычки
        if s.startswith('"') and s.endswith('"'):
            s = s[1:-1]
        # Обработать стандартные экранирования
        s = s.replace('\\n', '\n')
        s = s.replace('\\t', '\t')
        s = s.replace('\\r', '\r')
        s = s.replace('\\"', '"')
        s = s.replace('\\\\', '\\')
        return s
    
    def array(self, items):
        # items - список элементов массива
        return items
    
    def dict(self, items):
        # items - список кортежей (ключ, значение)
        result = {}
        for key, value in items:
            result[key] = value
        return result
    
    @v_args(inline=True)
    def dict_item(self, name, value):
        name_str = str(name)
        return (name_str, value)
    
    @v_args(inline=True)
    def reference(self, name):
        name_str = str(name)
        if name_str not in self.variables:
            raise ParseError(f"Неизвестная переменная: {name_str}")
        return self.variables[name_str]
    
    def statement(self, items):
        # items = [name_token, value]
        name_str = str(items[0])
        value = items[1]
        self.variables[name_str] = value
        return {'type': 'var', 'name': name_str, 'value': value}
    
    def start(self, items):
        # items - список всех statement
        return {'statements': items}


def parse_config(text: str):
    """Парсить конфигурационный файл"""
    grammar_dir = os.path.dirname(os.path.abspath(__file__))
    grammar_path = os.path.join(grammar_dir, 'grammar.lark')
    
    try:
        with open(grammar_path, 'r', encoding='utf-8') as f:
            grammar = f.read()
        
        parser = Lark(grammar, parser='lalr')
        tree = parser.parse(text)
        transformer = ConfigTransformer()
        result = transformer.transform(tree)
        return result
    except Exception as e:
        raise ParseError(f"Ошибка парсинга: {e}")
