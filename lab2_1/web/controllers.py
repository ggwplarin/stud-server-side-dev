class MainController:
    """Примитивный контроллер без зависимости от HTTP-слоя."""

    def say_hello(self, name: str) -> str:
        return f"Привет, {name}"

    def say_bye(self, name: str) -> str:
        return f"Пока, {name}"
