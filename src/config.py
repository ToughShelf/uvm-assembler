import argparse
from argparse import Namespace

TRUE_VALUES = frozenset({"on", "true", "yes", "1", "да", "вкл"})
FALSE_VALUES = frozenset({"off", "false", "no", "0", "нет", "выкл"})

class ConfigError(ValueError):
    pass

def parse_test_mode(value: str) -> bool:
    normalized = value.strip().lower()
    if normalized in TRUE_VALUES:
        return True
    if normalized in FALSE_VALUES:
        return False
    message = f"неверное значение режима: {value}"
    raise argparse.ArgumentTypeError(message)

def parse_args(argv: list[str] | None = None) -> Namespace:
    parser = argparse.ArgumentParser(
        description="Ассемблер учебной виртуальной машины",
    )
    parser.add_argument(
        "--source",
        dest="source",
        default=None,
        help="Путь к исходному файлу программы",
    )
    parser.add_argument(
        "--output",
        dest="output",
        default=None,
        help="Путь к двоичному файлу-результату",
    )
    parser.add_argument(
        "--test-mode",
        dest="test_mode",
        default=None,
        type=parse_test_mode,
        help="Режим тестирования (on/off)",
    )
    return parser.parse_args(argv)

def validate_config(args: Namespace) -> None:
    if not args.source:
        raise ConfigError("не задан путь к исходному файлу")
    if not args.output:
        raise ConfigError("не задан путь к двоичному файлу")
    if args.test_mode is None:
        raise ConfigError("не задан режим тестирования")
