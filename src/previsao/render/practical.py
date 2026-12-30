"""Compatibilidade: o quadro não exibe conselhos de rotina."""
import math


def number(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def tips(locations):
    """Mantém a API sem gerar conselhos; dados permanecem no quadro."""
    return []
