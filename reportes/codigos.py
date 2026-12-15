"""Código de seguimiento que recibe el vecino al reportar (HU-03).

8 caracteres tomados al azar con `secrets` de un alfabeto sin caracteres que se confunden al
leerlos o dictarlos (0 y O, 1 e I). Con 32 símbolos hay 32^8 (más de un billón) de códigos
posibles, así que no se pueden adivinar recorriéndolos.
"""
import secrets

ALFABETO = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
LONGITUD = 8


def generar_codigo() -> str:
    return "".join(secrets.choice(ALFABETO) for _ in range(LONGITUD))
