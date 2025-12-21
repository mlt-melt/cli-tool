import pytest
from parser import parse_config, ParseError


class TestNumbers:
    """Тесты для чисел"""
    
    def test_positive_number(self):
        result = parse_config("var x = 42")
        assert result['statements'][0]['value'] == 42
    
    def test_negative_number(self):
        result = parse_config("var x = -42")
        assert result['statements'][0]['value'] == -42
    
    def test_plus_number(self):
        result = parse_config("var x = +42")
        assert result['statements'][0]['value'] == 42
    
    def test_zero(self):
        result = parse_config("var x = 0")
        assert result['statements'][0]['value'] == 0


class TestStrings:
    """Тесты для строк"""
    
    def test_simple_string(self):
        result = parse_config('var x = "hello"')
        assert result['statements'][0]['value'] == "hello"
    
    def test_empty_string(self):
        result = parse_config('var x = ""')
        assert result['statements'][0]['value'] == ""
    
    def test_string_with_spaces(self):
        result = parse_config('var x = "hello world"')
        assert result['statements'][0]['value'] == "hello world"
    
    def test_string_with_escapes(self):
        result = parse_config('var x = "hello\\nworld"')
        assert result['statements'][0]['value'] == "hello\nworld"


class TestArrays:
    """Тесты для массивов"""
    
    def test_simple_array(self):
        result = parse_config("var x = {1. 2. 3.}")
        assert result['statements'][0]['value'] == [1, 2, 3]
    
    def test_empty_array(self):
        result = parse_config("var x = {}")
        assert result['statements'][0]['value'] == []
    
    def test_array_with_strings(self):
        result = parse_config('var x = {"a". "b". "c".}')
        assert result['statements'][0]['value'] == ["a", "b", "c"]
    
    def test_nested_array(self):
        result = parse_config("var x = {{1. 2.}. {3. 4.}.}")
        assert result['statements'][0]['value'] == [[1, 2], [3, 4]]
    
    def test_array_with_mixed_types(self):
        result = parse_config('var x = {1. "two". -3.}')
        assert result['statements'][0]['value'] == [1, "two", -3]


class TestDictionaries:
    """Тесты для словарей"""
    
    def test_simple_dict(self):
        result = parse_config("var x = dict(a = 1, b = 2)")
        assert result['statements'][0]['value'] == {'a': 1, 'b': 2}
    
    def test_empty_dict(self):
        result = parse_config("var x = dict()")
        assert result['statements'][0]['value'] == {}
    
    def test_dict_with_strings(self):
        result = parse_config('var x = dict(name = "John", city = "NYC")')
        assert result['statements'][0]['value'] == {'name': "John", 'city': "NYC"}
    
    def test_dict_with_arrays(self):
        result = parse_config("var x = dict(items = {1. 2. 3.})")
        assert result['statements'][0]['value'] == {'items': [1, 2, 3]}
    
    def test_nested_dict(self):
        result = parse_config("var x = dict(a = dict(b = 1, c = 2), d = 3)")
        assert result['statements'][0]['value'] == {'a': {'b': 1, 'c': 2}, 'd': 3}


class TestVariables:
    """Тесты для переменных и ссылок"""
    
    def test_simple_variable(self):
        result = parse_config("var x = 42")
        assert result['statements'][0]['name'] == 'x'
        assert result['statements'][0]['value'] == 42
    
    def test_variable_reference(self):
        result = parse_config("var x = 42\nvar y = [x]")
        assert result['statements'][1]['value'] == 42
    
    def test_variable_reference_in_dict(self):
        result = parse_config("var val = 100\nvar d = dict(num = [val])")
        assert result['statements'][1]['value'] == {'num': 100}
    
    def test_variable_reference_in_array(self):
        result = parse_config("var val = 5\nvar arr = {1. [val]. 9.}")
        assert result['statements'][1]['value'] == [1, 5, 9]
    
    def test_undefined_variable_reference(self):
        with pytest.raises(ParseError):
            parse_config("var x = [undefined]")


class TestErrors:
    """Тесты для обработки ошибок"""
    
    def test_unclosed_string(self):
        with pytest.raises(ParseError):
            parse_config('var x = "hello')
    
    def test_unclosed_array(self):
        with pytest.raises(ParseError):
            parse_config("var x = {1. 2")
    
    def test_unclosed_dict(self):
        with pytest.raises(ParseError):
            parse_config("var x = dict(a = 1")
    
    def test_invalid_syntax(self):
        with pytest.raises(ParseError):
            parse_config("var x =")
    
    def test_missing_equals(self):
        with pytest.raises(ParseError):
            parse_config("var x 42")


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
        result = parse_config(config)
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
        result = parse_config(config)
        training = result['statements'][3]['value']
        assert training['batch'] == 32
        assert training['epochs'] == 100
        assert training['layers'] == [128, 256, 512]


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
