mkdir -p reports
# по одной копии на компанию, но не больше четырех одновременно
tr '\n' '\0' < companies.txt | xargs -0 -P 4 -I {} sh -c '
  claude -p "Собери факты о компании $1 и укажи источники." \
    --allowedTools "WebSearch,WebFetch" \
    --max-budget-usd 0.50 > "reports/$1.md"
' _ {}
# отдельный запуск сводит результаты
claude -p "Прочитай файлы в папке reports и сведи в одну таблицу." \
  --allowedTools "Read,Glob"
