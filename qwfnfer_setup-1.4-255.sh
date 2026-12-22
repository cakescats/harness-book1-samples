# 1. Установка движка и веб-консоли
curl -fsSL https://raw.githubusercontent.com/Apolog1ze-Dev/QwFNfer/master/scripts/install.sh | bash

# 2. Модель: квант UD-Q4_K_XL (около 111 ГБ) и файл для работы с изображениями
hf download unsloth/Qwen3.8-Flash-Next-GGUF --include "UD-Q4_K_XL/*" "mmproj-F16.gguf"

# 3. Запуск консоли, она откроется на http://127.0.0.1:8090
qwfnfer
