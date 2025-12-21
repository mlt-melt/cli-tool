# Инструмент конвертации учебного конфигурационного языка

Командная строка для преобразования текста на учебном конфигурационном языке в формат YAML с использованием **Lark** — специализированного инструмента синтаксического разбора.

## Использование

```bash
cat config.cfg | python cli.py -o output.yaml
```

## Инструмент синтаксического разбора

Проект использует **Lark** (https://lark-parser.readthedocs.io/) — мощный и гибкий парсер, основанный на стандартных грамматиках (EBNF). Грамматика определена в файле [grammar.lark](grammar.lark).

## Синтаксис входного языка

### Числа
```
[+-]?\d+
var x = 42
var y = -100
```

### Строки
```
"текст"
var name = "John"
```

### Массивы
```
{ значение. значение. ... }
var nums = {1. 2. 3.}
var items = {"a". "b". "c".}
```

### Словари
```
dict(
 имя = значение,
 имя = значение,
 ...
)
var config = dict(
 host = "localhost",
 port = 5432
)
```

### Переменные и константы
```
var имя = значение
[имя]  # ссылка на переменную

var db_host = "localhost"
var config = dict(host = [db_host])
```

## Примеры

### Пример 1: Конфигурация БД

```
var db_host = "localhost"
var db_port = 5432
var db_name = "myapp"
var db_users = {"admin". "user1". "user2".}
var database_config = dict(
 host = [db_host],
 port = [db_port],
 name = [db_name],
 users = [db_users]
)
```

### Пример 2: Конфигурация обучения модели

```
var model_name = "resnet50"
var batch_size = 32
var epochs = 100
var learning_rate = 1
var layers = {128. 256. 512. 1024.}
var optimizer_config = dict(
 name = "adam",
 lr = [learning_rate],
 beta1 = 9,
 beta2 = 999
)
var training_config = dict(
 model = [model_name],
 batch = [batch_size],
 epochs = [epochs],
 hidden_layers = [layers],
 optimizer = [optimizer_config]
)
```

## Тестирование

```bash
python -m pytest test_parser.py -v
```

Все конструкции языка покрыты тестами:
- **Числа**: положительные, отрицательные, ноль
- **Строки**: простые, с экранированием, пустые
- **Массивы**: простые, вложенные, смешанные типы
- **Словари**: простые, вложенные, со ссылками
- **Переменные**: объявление, использование в массивах, словарях
- **Ошибки**: синтаксические ошибки, незаконченные конструкции

## Обработка ошибок

При синтаксических ошибках парсер выдает сообщение с указанием строки и колонки:

```
Ошибка на строке 1, колонка 5: Ожидается '='
```
