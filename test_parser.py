import pytest
from parser import Parser, ParseError


class TestNumbers:
    """Тесты для чисел"""
    
    def test_positive_number(self):
        p = Parser("var x = 42")
        result = p.parse()
        assert result['statements'][0]['value'] == 42
    
    def test_negative_number(self):
        p = Parser("var x = -42")
        result = p.parse()
        assert result['statements'][0]['value'] == -42
    
    def test_plus_number(self):
        p = Parser("var x = +42")
        result = p.parse()
        assert result['statements'][0]['value'] == 42
    
    def test_zero(self):
        p = Parser("var x = 0")
        result = p.parse()
        assert result['statements'][0]['value'] == 0


class TestStrings:
    """Тесты для строк"""
    
    def test_simple_string(self):
        p = Parser('var x = "hello"')
        result = p.parse()
        assert result['statements'][0]['value'] == "hello"
    
    def test_empty_string(self):
        p = Parser('var x = ""')
        result = p.parse()
        assert result['statements'][0]['value'] == ""
    
    def test_string_with_spaces(self):
        p = Parser('var x = "hello world"')
        result = p.parse()
        assert result['statements'][0]['value'] == "hello world"
    
    def test_string_with_escapes(self):
        p = Parser('var x = "hello\\nworld"')
        result = p.parse()
        assert result['statements'][0]['value'] == "hello\nworld"


class TestArrays:
    """Тесты для массивов"""
    
    def test_simple_array(self):
        p = Parser("var x = {1. 2. 3.}")
        result = p.parse()
        assert result['statements'][0]['value'] == [1, 2, 3]
    
    def test_empty_array(self):
        p = Parser("var x = {}")
        result = p.parse()
        assert result['statements'][0]['value'] == []
    
    def test_array_with_strings(self):
        p = Parser('var x = {"a". "b". "c".}')
        result = p.parse()
        assert result['statements'][0]['value'] == ["a", "b", "c"]
    
    def test_nested_array(self):
        p = Parser("var x = {{1. 2.}. {3. 4.}.}")
        result = p.parse()
        assert result['statements'][0]['value'] == [[1, 2], [3, 4]]
    
    def test_array_with_mixed_types(self):
        p = Parser('var x = {1. "two". -3.}')
        result = p.parse()
        assert result['statements'][0]['value'] == [1, "two", -3]


class TestDictionaries:
    """Тесты для словарей"""
    
    def test_simple_dict(self):
        p = Parser("var x = dict(a = 1, b = 2)")
        result = p.parse()
        assert result['statements'][0]['value'] == {'a': 1, 'b': 2}
    
    def test_empty_dict(self):
        p = Parser("var x = dict()")
        result = p.parse()
        assert result['statements'][0]['value'] == {}
    
    def test_dict_with_strings(self):
        p = Parser('var x = dict(name = "John", city = "NYC")')
        result = p.parse()
        assert result['statements'][0]['value'] == {'name': "John", 'city': "NYC"}
    
    def test_dict_with_arrays(self):
        p = Parser("var x = dict(items = {1. 2. 3.})")
        result = p.parse()
        assert result['statements'][0]['value'] == {'items': [1, 2, 3]}
    
    def test_nested_dict(self):
        p = Parser("var x = dict(a = dict(b = 1, c = 2), d = 3)")
        result = p.parse()
        assert result['statements'][0]['value'] == {'a': {'b': 1, 'c': 2}, 'd': 3}


class TestVariables:
    """Тесты для переменных и ссылок"""
    
    def test_simple_variable(self):
        p = Parser("var x = 42")
        result = p.parse()
        assert p.variables['x'] == 42
    
    def test_variable_reference(self):
        p = Parser("var x = 42\nvar y = [x]")
        result = p.parse()
        assert result['statements'][1]['value'] == 42
    
    def test_variable_reference_in_dict(self):
        p = Parser("var val = 100\nvar d = dict(num = [val])")
        result = p.parse()
        assert result['statements'][1]['value'] == {'num': 100}
    
    def test_variable_reference_in_array(self):
        p = Parser("var val = 5\nvar arr = {1. [val]. 9.}")
        result = p.parse()
        assert result['statements'][1]['value'] == [1, 5, 9]
    
    def test_undefined_variable_reference(self):
        p = Parser("var x = [undefined]")
        with pytest.raises(ParseError):
            p.parse()


class TestErrors:
    """Тесты для обработки ошибок"""
    
    def test_unclosed_string(self):
        p = Parser('var x = "hello')
        with pytest.raises(ParseError):
            p.parse()
    
    def test_unclosed_array(self):
        p = Parser("var x = {1. 2")
        with pytest.raises(ParseError):
            p.parse()
    
    def test_unclosed_dict(self):
        p = Parser("var x = dict(a = 1")
        with pytest.raises(ParseError):
            p.parse()
    
    def test_invalid_syntax(self):
        p = Parser("var x =")
        with pytest.raises(ParseError):
            p.parse()
    
    def test_missing_equals(self):
        p = Parser("var x 42")
        with pytest.raises(ParseError):
            p.parse()


class TestComplexConfigs:
    """Тесты для сложных конфигураций"""
    
    def test_database_config(self):
        config = """
var db_host = "localhost"
var db_port = 5432
var db_users = {"admin". "user1". "user2".}
var config = dict(
 host = [db_host],
 port = [db_port],
 users = [db_users]
)
"""
        p = Parser(config)
        result = p.parse()
        db_config = result['statements'][3]['value']
        assert db_config['host'] == "localhost"
        assert db_config['port'] == 5432
        assert db_config['users'] == ["admin", "user1", "user2"]
    
    def test_ml_training_config(self):
        config = """
var batch_size = 32
var epochs = 100
var layers = {128. 256. 512.}
var training = dict(
 batch = [batch_size],
 epochs = [epochs],
 layers = [layers]
)
"""
        p = Parser(config)
        result = p.parse()
        training = result['statements'][3]['value']
        assert training['batch'] == 32
        assert training['epochs'] == 100
        assert training['layers'] == [128, 256, 512]


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
