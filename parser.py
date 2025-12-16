import re
from typing import Any, Dict, List


class ParseError(Exception):
    """Исключение для синтаксических ошибок парсера"""
    pass


class Lexer:
    """Лексический анализатор"""
    
    def __init__(self, text: str):
        self.text = text
        self.pos = 0
        self.line = 1
        self.col = 1
    
    def error(self, msg: str) -> None:
        raise ParseError(f"Ошибка на строке {self.line}, колонка {self.col}: {msg}")
    
    def skip_whitespace(self) -> None:
        while self.pos < len(self.text) and self.text[self.pos] in ' \t\n\r':
            if self.text[self.pos] == '\n':
                self.line += 1
                self.col = 1
            else:
                self.col += 1
            self.pos += 1
    
    def peek(self) -> str:
        self.skip_whitespace()
        if self.pos >= len(self.text):
            return ''
        return self.text[self.pos]
    
    def consume(self, char: str) -> None:
        self.skip_whitespace()
        if self.pos >= len(self.text) or self.text[self.pos] != char:
            self.error(f"Ожидается '{char}'")
        self.pos += 1
        self.col += 1
    
    def get_keyword(self) -> str:
        self.skip_whitespace()
        match = re.match(r'[a-zA-Z_]\w*', self.text[self.pos:])
        if not match:
            return ''
        keyword = match.group(0)
        self.pos += len(keyword)
        self.col += len(keyword)
        return keyword
    
    def get_number(self) -> int:
        self.skip_whitespace()
        match = re.match(r'[+-]?\d+', self.text[self.pos:])
        if not match:
            self.error("Ожидается число")
        number = int(match.group(0))
        self.pos += len(match.group(0))
        self.col += len(match.group(0))
        return number
    
    def get_string(self) -> str:
        self.skip_whitespace()
        if self.pos >= len(self.text) or self.text[self.pos] != '"':
            self.error("Ожидается '\"'")
        self.pos += 1
        self.col += 1
        
        result = []
        while self.pos < len(self.text) and self.text[self.pos] != '"':
            if self.text[self.pos] == '\\' and self.pos + 1 < len(self.text):
                self.pos += 1
                self.col += 1
                next_char = self.text[self.pos]
                if next_char == 'n':
                    result.append('\n')
                elif next_char == 't':
                    result.append('\t')
                elif next_char == '"':
                    result.append('"')
                elif next_char == '\\':
                    result.append('\\')
                else:
                    result.append(next_char)
                self.pos += 1
                self.col += 1
            else:
                if self.text[self.pos] == '\n':
                    self.line += 1
                    self.col = 1
                else:
                    self.col += 1
                result.append(self.text[self.pos])
                self.pos += 1
        
        if self.pos >= len(self.text):
            self.error("Неоконченная строка")
        
        self.pos += 1  # закрывающая кавычка
        self.col += 1
        
        return ''.join(result)


class Parser:
    def __init__(self, text: str):
        self.lexer = Lexer(text)
        self.variables: Dict[str, Any] = {}
    
    def parse(self) -> Dict[str, Any]:
        """Главная функция парсинга"""
        statements = []
        
        while self.lexer.peek():
            statements.append(self.parse_var())
        
        return {'statements': statements}
    
    def parse_var(self) -> Dict[str, Any]:
        """Парсить: var имя = значение"""
        keyword = self.lexer.get_keyword()
        if keyword != 'var':
            self.lexer.error("Ожидается 'var'")
        
        name = self.lexer.get_keyword()
        if not name:
            self.lexer.error("Ожидается имя переменной")
        
        self.lexer.consume('=')
        
        value = self.parse_value()
        self.variables[name] = value
        
        return {'type': 'var', 'name': name, 'value': value}
    
    def parse_value(self) -> Any:
        """Парсить значение: число, строка, массив или словарь"""
        ch = self.lexer.peek()
        
        if ch == '"':
            return self.lexer.get_string()
        elif ch == '{':
            return self.parse_array()
        elif ch == 'd':
            keyword = self.lexer.get_keyword()
            if keyword == 'dict':
                return self.parse_dict()
            else:
                self.lexer.error(f"Неизвестное слово: {keyword}")
        elif ch == '[':
            return self.parse_reference()
        elif ch in '+-' or ch.isdigit():
            return self.lexer.get_number()
        else:
            self.lexer.error("Ожидается значение")
    
    def parse_array(self) -> List[Any]:
        """Парсить массив: { значение. значение. ... }"""
        self.lexer.consume('{')
        
        result = []
        
        while self.lexer.peek() != '}':
            result.append(self.parse_value())
            
            self.lexer.skip_whitespace()
            if self.lexer.pos < len(self.lexer.text) and self.lexer.text[self.lexer.pos] == '.':
                self.lexer.pos += 1
                self.lexer.col += 1
            elif self.lexer.peek() != '}':
                self.lexer.error("Ожидается '.' или '}'")
        
        self.lexer.consume('}')
        return result
    
    def parse_dict(self) -> Dict[str, Any]:
        """Парсить словарь: dict( имя = значение, ... )"""
        self.lexer.consume('(')
        
        result = {}
        
        while self.lexer.peek() != ')':
            name = self.lexer.get_keyword()
            if not name:
                self.lexer.error("Ожидается имя поля словаря")
            
            self.lexer.consume('=')
            value = self.parse_value()
            result[name] = value
            
            self.lexer.skip_whitespace()
            if self.lexer.pos < len(self.lexer.text) and self.lexer.text[self.lexer.pos] == ',':
                self.lexer.pos += 1
                self.lexer.col += 1
            elif self.lexer.peek() != ')':
                self.lexer.error("Ожидается ',' или ')'")
        
        self.lexer.consume(')')
        return result
    
    def parse_reference(self) -> Any:
        """Парсить ссылку на константу: [имя]"""
        self.lexer.consume('[')
        
        name = self.lexer.get_keyword()
        if not name:
            self.lexer.error("Ожидается имя переменной")
        
        self.lexer.consume(']')
        
        if name not in self.variables:
            self.lexer.error(f"Неизвестная переменная: {name}")
        
        return self.variables[name]
