import sys
import argparse
import yaml
from parser import Parser, ParseError


def main():
    parser = argparse.ArgumentParser(description='Конвертор учебного конфигурационного языка в YAML')
    parser.add_argument('-o', '--output', required=True, help='Выходной файл YAML')
    
    args = parser.parse_args()
    
    try:
        # Читать из stdin
        input_text = sys.stdin.read()
        
        # Парсить
        p = Parser(input_text)
        result = p.parse()
        
        # Вывести в YAML
        with open(args.output, 'w', encoding='utf-8') as f:
            yaml.dump(result, f, allow_unicode=True, default_flow_style=False)
        
        print(f"Успешно преобразовано в {args.output}")
    
    except ParseError as e:
        print(f"Ошибка парсинга: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
