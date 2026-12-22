# Создаем директорию для профиля агента
mkdir -p ~/.hermes-codeguard
export HERMES_HOME=~/.hermes-codeguard

# Запускаем первичную настройку профиля
hermes setup
