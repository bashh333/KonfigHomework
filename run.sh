#!/bin/sh
set -eu
cd "$(dirname "$0")"

menu() {
    printf '%s\n' 'Запуск: ./run.sh НОМЕР' \
        '1 — Веб-сервер' '2 — Метеостанция' '3 — Библиотека' \
        '4 — Ручной ввод' '5 — Обработка ошибок' \
        '6 — Автоматические тесты' '7 — История коммитов'
}

case "$#" in
    0) menu; exit 0 ;;
    1) ;;
    *) menu >&2; exit 2 ;;
esac

case "$1" in
    7) exec git --no-pager log --oneline ;;
    [1-6]) ;;
    *) menu >&2; exit 2 ;;
esac

python=.venv/bin/python
if ! "$python" -c 'import lark, tomli, tomli_w' 2>/dev/null; then
    make build
fi

translate() {
    output=".venv/demo-$1.toml"
    "$python" -m src -o "$output"
    printf '\nРезультат TOML (%s):\n' "$output"
    cat "$output"
}

example() {
    input="examples/$1.conf"
    printf 'Исходный текст (%s):\n' "$input"
    cat "$input"
    translate "$1" < "$input"
}

case "$1" in
    1) example server ;;
    2) example weather ;;
    3) example library ;;
    4)
        printf '%s\n' 'Введите конфигурацию, затем Enter и Ctrl+D.'
        translate manual
        ;;
    5)
        for source in '$[port: 01]' '$[port: ^{unknown}]'; do
            printf '\nОжидаем ошибку для: %s\n' "$source"
            if printf '%s\n' "$source" | "$python" -m src -o /dev/null; then
                echo 'Ошибка: программа приняла неверный ввод.' >&2
                exit 1
            else
                status=$?
                [ "$status" -eq 1 ] || exit "$status"
            fi
        done
        ;;
    6) exec make test ;;
esac
