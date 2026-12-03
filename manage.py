#!/usr/bin/env python
"""Punto de entrada de los comandos de Django (runserver, migrate, check...)."""
import os
import sys


def main():
    # Por defecto se usa la configuración de desarrollo (perfil dev).
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")
    from django.core.management import execute_from_command_line

    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
