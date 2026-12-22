# Session Handoff

## Last session ended because
Контекстное окно исчерпано на middle шаге миграции таблицы orders.

## Do this first
1. Проверь, применилась ли миграция 0007_add_orders_status
   (могла выполниться частично — смотри README в migrations/).
2. Не перезапускай тесты пачкой — test_orders_bulk падает по таймауту,
   это известная проблема окружения, а не баг фичи.

## Do NOT
- Не трогай feature F05, она специально оставлена active — там
  еще не дописан rollback для миграции.
