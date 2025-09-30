#!/usr/bin/env python
import os
import sys



def main():
    # CHANGE: Is string ko apne project package ke naam par set rakho.
    # Tumhaare case me folder "todo_backend/" hai jisme settings.py bhi hai:
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "todo_backend.settings")

    # Agar tumhara project folder "config/" hota, to:
    # os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

    from django.core.management import execute_from_command_line
    execute_from_command_line(sys.argv)

if __name__ == "__main__":
    main()

