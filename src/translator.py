"""Parse the input language and evaluate declarations in source order."""

from pathlib import Path

import tomli_w
from lark import Lark, Transformer, UnexpectedInput, v_args
from lark.exceptions import VisitError

GRAMMAR = Path(__file__).with_name("language.lark")
PARSER = Lark.open(str(GRAMMAR), parser="lalr", maybe_placeholders=False)


def fail(token, message):
    """Report a semantic error at the offending name."""
    raise ValueError(f"{token.line}:{token.column}: {message}: {token}")


@v_args(inline=True)
class Evaluator(Transformer):
    """Evaluate one document with a private constant table."""

    def __init__(self):
        """Start with no declared constants."""
        super().__init__()
        self.constants = {}

    def integer(self, token):
        """Convert signed decimal text to an integer."""
        return int(token)

    def string(self, token):
        """Remove the opening marker and the closing quote."""
        return token[2:-1]

    def declaration(self, name, value):
        """Bind a name once, after evaluating its value."""
        if name in self.constants:
            fail(name, "Повторная константа")
        self.constants[name] = value

    def reference(self, name):
        """Resolve a previously declared constant."""
        if name not in self.constants:
            fail(name, "Неизвестная константа")
        return self.constants[name]

    def pair(self, name, value):
        """Retain the key position until duplicate checking."""
        return name, value

    def dictionary(self, *pairs):
        """Build a mapping without silently overwriting keys."""
        result = {}
        for name, value in pairs:
            if name in result:
                fail(name, "Повторный ключ")
            result[str(name)] = value
        return result

    def start(self, *items):
        """Use the final value as the TOML document."""
        root = items[-1]
        if not isinstance(root, dict):
            raise ValueError("Ожидается корневой словарь")
        return root


def translate(source):
    """Return TOML or raise ValueError for invalid input."""
    try:
        tree = PARSER.parse(source)
        return tomli_w.dumps(Evaluator().transform(tree))
    except UnexpectedInput as error:
        position = f"{error.line}:{error.column}"
        context = error.get_context(source).rstrip()
        message = f"{position}: Синтаксическая ошибка\n{context}"
        raise ValueError(message) from error
    except VisitError as error:
        raise ValueError(str(error.orig_exc)) from error
