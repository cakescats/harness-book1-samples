import copy


class TransactionalState:
    """Реализация паттерна саги: снимок состояния плюс стек
    компенсирующих действий для уже выполненных шагов."""

    def __init__(self, initial_state: dict):
        self._state = copy.deepcopy(initial_state)
        self._snapshots = []
        self._compensations = []

    @property
    def state(self):
        return self._state

    def checkpoint(self):
        """Зафиксировать состояние перед началом цепочки действий,
        которую в случае сбоя нужно будет откатить целиком."""
        self._snapshots.append(copy.deepcopy(self._state))

    def commit(self):
        """Цепочка действий успешно завершена — снимок и
        накопленные компенсации больше не нужны."""
        if self._snapshots:
            self._snapshots.pop()
        self._compensations.clear()

    def register_compensation(self, action_name, compensate_func, compensate_args):
        """Зарегистрировать компенсацию сразу после того, как
        соответствующее основное действие успешно выполнено —
        не раньше и не позже."""
        self._compensations.append((action_name, compensate_func, compensate_args))

    def rollback(self):
        """Откатить все уже выполненные действия цепочки в
        обратном порядке, затем восстановить состояние из снимка."""
        while self._compensations:
            action_name, compensate_func, compensate_args = self._compensations.pop()
            print(f"[Откат] Компенсирую действие: {action_name}")
            try:
                compensate_func(*compensate_args)
            except Exception as e:
                # Компенсация тоже может не выполниться — это уже
                # не техническая, а операционная проблема, и здесь
                # нужна эскалация человеку, а не тихое игнорирование.
                print(f"[Откат] КРИТИЧНО: не удалось компенсировать "
                      f"'{action_name}': {e}. Требуется ручное вмешательство.")

        if self._snapshots:
            self._state = self._snapshots.pop()
        print("[Откат] Состояние восстановлено")


# Демонстрация на примере бронирования поездки: отель бронируется
# успешно, билет — падает с неповторяемой ошибкой, и откат должен
# отменить уже сделанное бронирование отеля.

def book_hotel(state, hotel_id):
    state["hotel"] = hotel_id
    return f"отель {hotel_id} забронирован"

def cancel_hotel(hotel_id):
    print(f"[Компенсация] отмена бронирования отеля {hotel_id}")

def book_flight(state, flight_id):
    raise RuntimeError("платежная система авиакомпании недоступна")


if __name__ == "__main__":
    trip_state = TransactionalState({"hotel": None, "flight": None})
    trip_state.checkpoint()

    try:
        result = book_hotel(trip_state.state, "H100")
        print(result)
        trip_state.register_compensation("book_hotel", cancel_hotel, ("H100",))

        book_flight(trip_state.state, "F200")
        trip_state.register_compensation(
            "book_flight", lambda fid: print(f"[Компенсация] отмена рейса {fid}"), ("F200",)
        )

        trip_state.commit()
        print("Поездка полностью забронирована")

    except Exception as e:
        print(f"Цепочка бронирования прервана: {e}")
        trip_state.rollback()

    print("Итоговое состояние поездки:", trip_state.state)
