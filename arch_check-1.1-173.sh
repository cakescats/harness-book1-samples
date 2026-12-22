#!/bin/bash
# Пример выполнимой архитектурной проверки
grep -r "require('fs')" src/renderer/ && exit 1 || echo "OK: no direct fs access in renderer"
