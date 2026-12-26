"""
Учебный проект «Видеопрокат / медиатека».

Консольное приложение, которое хранит каталог книг, фильмов и игр
и показывает на практике основные принципы ООП:

    * абстракцию      - абстрактный класс Media;
    * инкапсуляцию    - приватные поля и свойства с проверкой значений;
    * наследование    - классы Book, Film и Game;
    * полиморфизм     - метод to_string(), свой у каждого наследника;
    * композицию      - класс Library, который владеет объектами Media;
    * перегрузку операций, исключения и управление ресурсами.

Запуск:  python3 media_library.py
"""

# Разрешает писать подсказки типов вида list[Media] и ссылаться на классы,
# которые объявлены ниже по файлу.
from __future__ import annotations

# ABC и abstractmethod нужны для создания абстрактного класса.
from abc import ABC, abstractmethod

# date нужен, чтобы узнать текущий год и не пропустить год «из будущего».
from datetime import date


# ============================================================================
# 1. СОБСТВЕННОЕ ИСКЛЮЧЕНИЕ
# ============================================================================

class MediaNotFound(Exception):
    """Возникает, когда нужного элемента нет в каталоге.

    Отдельный класс нужен, чтобы отличать ситуацию «ничего не найдено»
    от ситуации «введены неверные данные» (для неё есть ValueError).
    """

    def __init__(self, title: str) -> None:
        # Передаём готовый текст ошибки в конструктор базового класса Exception.
        # Именно этот текст увидит пользователь.
        super().__init__(f"В каталоге нет элемента «{title}».")


# ============================================================================
# 2. ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ============================================================================
# Проверки вынесены в функции, чтобы не повторять один и тот же код
# в сеттерах разных классов.

def check_text(value: str, field_name: str) -> str:
    """Проверяет, что строка не пустая, и возвращает её без крайних пробелов."""
    if not isinstance(value, str) or not value.strip():
        # ValueError - стандартное исключение Python для неверных значений.
        # В C++ ему соответствует std::invalid_argument.
        raise ValueError(f"Поле «{field_name}» не может быть пустым.")
    return value.strip()


def check_positive_int(value: int, field_name: str) -> int:
    """Проверяет, что значение - целое число больше нуля."""
    # bool в Python является подклассом int (True == 1),
    # поэтому логические значения отсекаем отдельно.
    if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
        raise ValueError(f"Поле «{field_name}» должно быть целым числом больше нуля.")
    return value


def normalize(text: str) -> str:
    """Приводит строку к единому виду для сравнения и поиска.

    casefold() убирает разницу между большими и маленькими буквами.
    Букву «ё» заменяем на «е»: иначе «Елка» и «Ёлка» считались бы разными
    названиями, а при сортировке «ё» оказалась бы после буквы «я».
    """
    return text.strip().casefold().replace("ё", "е")


# ============================================================================
# 3. АБСТРАКТНЫЙ БАЗОВЫЙ КЛАСС
# ============================================================================

class Media(ABC):
    """Любой элемент медиатеки: общие данные и общее поведение.

    АБСТРАКЦИЯ. Класс унаследован от ABC и содержит абстрактные методы,
    поэтому создать объект Media напрямую нельзя: Python выдаст TypeError.
    Можно создавать только объекты наследников - Book, Film и Game.
    """

    # Самый ранний допустимый год выпуска. Это поле класса, а не объекта:
    # оно общее для всех экземпляров. Наследники задают своё значение.
    MIN_YEAR = 1

    def __init__(self, title: str, year: int) -> None:
        # Здесь нет присваивания в self.__title напрямую. Запись self.title = ...
        # вызывает сеттер, а значит, проверка сработает уже при создании объекта,
        # и объект с неверными данными просто не появится.
        self.title = title
        self.year = year

    # ---------------------------- Инкапсуляция ------------------------------
    # Два подчёркивания в начале имени (__title) делают поле приватным:
    # Python переименовывает его в _Media__title, и обращение media.__title
    # снаружи класса приводит к ошибке AttributeError.
    #
    # @property        - геттер, вызывается при чтении:  print(media.title)
    # @title.setter   - сеттер, вызывается при записи:  media.title = "..."

    @property
    def title(self) -> str:
        """Геттер: возвращает название."""
        return self.__title

    @title.setter
    def title(self, value: str) -> None:
        """Сеттер: сохраняет название, если оно не пустое."""
        self.__title = check_text(value, "Название")

    @property
    def year(self) -> int:
        """Геттер: возвращает год выпуска."""
        return self.__year

    @year.setter
    def year(self, value: int) -> None:
        """Сеттер: сохраняет год, если он попадает в допустимый диапазон."""
        check_positive_int(value, "Год выпуска")
        # Текущий год узнаём при каждой проверке, а не пишем числом в коде,
        # чтобы программа не устарела.
        current_year = date.today().year
        # self.MIN_YEAR берётся из класса самого объекта: для фильма это
        # Film.MIN_YEAR, для игры - Game.MIN_YEAR.
        if not self.MIN_YEAR <= value <= current_year:
            raise ValueError(
                f"Год выпуска должен быть от {self.MIN_YEAR} до {current_year}."
            )
        self.__year = value

    # -------------------------- Абстрактные методы --------------------------
    # Это аналог чисто виртуальных методов C++:
    #     virtual std::string to_string() const = 0;
    # Базовый класс только объявляет, что метод должен быть,
    # а реализацию обязан написать каждый наследник.

    @property
    @abstractmethod
    def type_name(self) -> str:
        """Название типа для вывода на экран: «Книга», «Фильм» или «Игра»."""

    @abstractmethod
    def to_string(self) -> str:
        """Полное описание элемента одной строкой."""

    # ------------------------ Общая логика наследников ----------------------
    # Одно подчёркивание в начале имени (_common_info) - это соглашение:
    # метод предназначен для самого класса и его наследников (protected в C++).

    def _common_info(self) -> str:
        """Общая часть описания: тип, название и год есть у любого элемента."""
        return f"[{self.type_name}] «{self.title}», {self.year} г."

    def _key(self) -> tuple:
        """Набор значений, по которому элементы сравниваются между собой.

        Кортежи сравниваются слева направо: сначала названия, а если они
        совпали - годы, затем типы. Поэтому сортировка идёт по названию.
        """
        return (normalize(self.title), self.year, self.type_name)

    # -------------------------- Перегрузка операций -------------------------

    def __str__(self) -> str:
        """Вызывается в print(media) и str(media). Аналог operator<< в C++.

        Метод написан один раз в базовом классе, но выводит разный текст:
        self.to_string() вызывает версию того класса, к которому
        на самом деле относится объект.
        """
        return self.to_string()

    def __eq__(self, other: object) -> bool:
        """Операция ==. Нужна, чтобы находить одинаковые элементы."""
        if not isinstance(other, Media):
            # NotImplemented сообщает Python, что мы не умеем сравнивать
            # Media с объектом такого типа.
            return NotImplemented
        return self._key() == other._key()

    def __lt__(self, other: object) -> bool:
        """Операция <. Её использует функция sorted() при сортировке каталога."""
        if not isinstance(other, Media):
            return NotImplemented
        return self._key() < other._key()


# ============================================================================
# 4. НАСЛЕДНИКИ
# ============================================================================
# НАСЛЕДОВАНИЕ. Название, год, их проверка и операции сравнения уже есть
# в Media. Каждый наследник добавляет только то, что отличает его от других.

class Book(Media):
    """Книга: кроме общих данных хранит автора и число страниц."""

    def __init__(self, title: str, year: int, author: str, pages: int) -> None:
        # super() вызывает конструктор базового класса,
        # который сохранит название и год.
        super().__init__(title, year)
        self.author = author
        self.pages = pages

    @property
    def author(self) -> str:
        """Геттер: возвращает автора."""
        return self.__author

    @author.setter
    def author(self, value: str) -> None:
        """Сеттер: сохраняет автора, если строка не пустая."""
        self.__author = check_text(value, "Автор")

    @property
    def pages(self) -> int:
        """Геттер: возвращает число страниц."""
        return self.__pages

    @pages.setter
    def pages(self, value: int) -> None:
        """Сеттер: сохраняет число страниц, если оно больше нуля."""
        self.__pages = check_positive_int(value, "Число страниц")

    @property
    def type_name(self) -> str:
        """Реализация абстрактного свойства базового класса."""
        return "Книга"

    def to_string(self) -> str:
        """ПОЛИМОРФИЗМ: своя версия метода, объявленного в Media."""
        return f"{self._common_info()}, автор: {self.author}, {self.pages} стр."

    def _key(self) -> tuple:
        # Расширяем ключ базового класса автором: книги разных авторов
        # с одинаковым названием и годом - это разные книги.
        return super()._key() + (normalize(self.author),)


class Film(Media):
    """Фильм: кроме общих данных хранит режиссёра и длительность."""

    # Переопределяем поле базового класса. Самый старый сохранившийся фильм,
    # «Сцена в саду Раундхэй», снят в 1888 году.
    MIN_YEAR = 1888

    def __init__(self, title: str, year: int, director: str, duration: int) -> None:
        super().__init__(title, year)
        self.director = director
        self.duration = duration

    @property
    def director(self) -> str:
        """Геттер: возвращает режиссёра."""
        return self.__director

    @director.setter
    def director(self, value: str) -> None:
        """Сеттер: сохраняет режиссёра, если строка не пустая."""
        self.__director = check_text(value, "Режиссёр")

    @property
    def duration(self) -> int:
        """Геттер: возвращает длительность в минутах."""
        return self.__duration

    @duration.setter
    def duration(self, value: int) -> None:
        """Сеттер: сохраняет длительность, если она больше нуля."""
        self.__duration = check_positive_int(value, "Длительность")

    @property
    def type_name(self) -> str:
        """Реализация абстрактного свойства базового класса."""
        return "Фильм"

    def to_string(self) -> str:
        """ПОЛИМОРФИЗМ: описание фильма отличается от описания книги."""
        return f"{self._common_info()}, режиссёр: {self.director}, {self.duration} мин."

    def _key(self) -> tuple:
        # Для фильма ключ дополняем режиссёром.
        return super()._key() + (normalize(self.director),)


class Game(Media):
    """Игра: кроме общих данных хранит разработчика и платформу."""

    # Одна из первых компьютерных игр, Bertie the Brain, появилась в 1950 году.
    MIN_YEAR = 1950

    def __init__(self, title: str, year: int, developer: str, platform: str) -> None:
        super().__init__(title, year)
        self.developer = developer
        self.platform = platform

    @property
    def developer(self) -> str:
        """Геттер: возвращает разработчика."""
        return self.__developer

    @developer.setter
    def developer(self, value: str) -> None:
        """Сеттер: сохраняет разработчика, если строка не пустая."""
        self.__developer = check_text(value, "Разработчик")

    @property
    def platform(self) -> str:
        """Геттер: возвращает платформу."""
        return self.__platform

    @platform.setter
    def platform(self, value: str) -> None:
        """Сеттер: сохраняет платформу, если строка не пустая."""
        self.__platform = check_text(value, "Платформа")

    @property
    def type_name(self) -> str:
        """Реализация абстрактного свойства базового класса."""
        return "Игра"

    def to_string(self) -> str:
        """ПОЛИМОРФИЗМ: у игры выводятся разработчик и платформа."""
        return (
            f"{self._common_info()}, разработчик: {self.developer}, "
            f"платформа: {self.platform}"
        )

    def _key(self) -> tuple:
        # Одна и та же игра на разных платформах - это разные элементы
        # каталога, поэтому в ключ входит и платформа.
        return super()._key() + (normalize(self.developer), normalize(self.platform))


# ============================================================================
# 5. КАТАЛОГ
# ============================================================================

class Library:
    """Медиатека: владеет коллекцией объектов и управляет ею.

    КОМПОЗИЦИЯ. Library не является наследником Media, а содержит объекты
    Media внутри себя (отношение «имеет», а не «является»).
    """

    def __init__(self) -> None:
        # Один список хранит книги, фильмы и игры вместе, потому что все они
        # являются Media. В C++ это был бы std::vector<std::unique_ptr<Media>>.
        # Список приватный: менять его можно только через методы класса.
        self.__items: list[Media] = []

    # ------------------------- Управление ресурсами -------------------------
    # Методы __enter__ и __exit__ позволяют писать «with Library() as library:».
    # Это ближайший аналог RAII в Python: __exit__ выполнится при выходе
    # из блока with в любом случае, даже если внутри возникло исключение.
    # В C++ эту роль играет деструктор.

    def __enter__(self) -> Library:
        """Вызывается при входе в блок with, возвращает сам каталог."""
        return self

    def __exit__(self, exc_type, exc_value, traceback) -> None:
        """Вызывается при выходе из блока with и освобождает коллекцию."""
        # После очистки списка на объекты больше никто не ссылается, и Python
        # сам удалит их из памяти. Ручного delete в языке нет.
        self.__items.clear()

    def __len__(self) -> int:
        """Операция len(library): число элементов в каталоге."""
        return len(self.__items)

    # -------------------------- Операции с каталогом ------------------------

    def add(self, media: Media) -> None:
        """Добавляет элемент в каталог. Повторы не допускаются."""
        if not isinstance(media, Media):
            raise ValueError("В каталог можно добавить только книгу, фильм или игру.")
        # Оператор in сравнивает media с каждым элементом списка
        # через перегруженную операцию ==.
        if media in self.__items:
            raise ValueError(f"«{media.title}» уже есть в каталоге.")
        self.__items.append(media)

    def find(self, title: str) -> list[Media]:
        """Ищет элементы по названию или его части, регистр букв не важен.

        Возвращает список, потому что названия могут совпадать: например,
        «Солярис» - это и книга, и фильм. Если совпадений нет,
        возбуждает исключение MediaNotFound.
        """
        query = normalize(check_text(title, "Название для поиска"))
        found = [media for media in self.__items if query in normalize(media.title)]
        if not found:
            raise MediaNotFound(title.strip())
        return sorted(found)

    def remove(self, media: Media) -> None:
        """Удаляет элемент из каталога."""
        try:
            # Метод списка remove() тоже использует перегруженную операцию ==.
            self.__items.remove(media)
        except ValueError:
            # Стандартную ошибку списка заменяем своей, понятной по смыслу.
            # from None убирает из сообщения исходную ошибку.
            raise MediaNotFound(media.title) from None

    def print_all(self) -> None:
        """Выводит весь каталог, отсортированный по названию."""
        if not self.__items:
            print("Каталог пуст.")
            return
        # sorted() сравнивает элементы операцией <, то есть методом __lt__.
        print_numbered(sorted(self.__items))

    def statistics(self) -> dict[str, int]:
        """Считает, сколько в каталоге элементов каждого типа."""
        result: dict[str, int] = {}
        for media in self.__items:
            # get() возвращает 0, если такой тип встретился впервые.
            # Проверять тип через if не нужно: объект сам сообщает его
            # с помощью полиморфного свойства type_name.
            result[media.type_name] = result.get(media.type_name, 0) + 1
        return result


# ============================================================================
# 6. ВВОД И ВЫВОД
# ============================================================================

def print_numbered(items: list[Media]) -> None:
    """Выводит элементы пронумерованным списком.

    ПОЛИМОРФИЗМ В ДЕЙСТВИИ: функция знает только о базовом классе Media,
    но для каждого объекта выводится описание именно его типа.
    """
    for number, media in enumerate(items, start=1):
        print(f"{number}. {media}")


def ask_int(prompt: str) -> int:
    """Спрашивает целое число и повторяет вопрос, пока его не введут."""
    while True:
        try:
            return int(input(prompt))
        except ValueError:
            # int() возбуждает ValueError, если строка не является числом.
            print("Нужно ввести целое число. Попробуйте ещё раз.")


# ============================================================================
# 7. ПУНКТЫ МЕНЮ
# ============================================================================
# Каждому пункту меню соответствует одна функция. Ошибки здесь
# не перехватываются: их обрабатывает общий цикл в функции run_menu().

def menu_add(library: Library) -> None:
    """Пункт «Добавить»: спрашивает данные и создаёт объект нужного класса."""
    print("Что добавить?  1 - книгу,  2 - фильм,  3 - игру")
    kind = input("Ваш выбор: ").strip()
    if kind not in ("1", "2", "3"):
        raise ValueError("Такого типа нет. Введите 1, 2 или 3.")

    # Эти данные есть у любого элемента, поэтому спрашиваем их один раз.
    title = input("Название: ")
    year = ask_int("Год выпуска: ")

    # Остальные вопросы зависят от типа. Значения проверяют сеттеры классов.
    # Переменная media имеет базовый тип, а хранит объект наследника.
    media: Media
    if kind == "1":
        media = Book(title, year, input("Автор: "), ask_int("Число страниц: "))
    elif kind == "2":
        media = Film(title, year, input("Режиссёр: "), ask_int("Длительность, мин.: "))
    else:
        media = Game(title, year, input("Разработчик: "), input("Платформа: "))

    library.add(media)
    print(f"Добавлено: {media}")


def menu_find(library: Library) -> None:
    """Пункт «Найти»: выводит все элементы, подходящие по названию."""
    print_numbered(library.find(input("Название или его часть: ")))


def menu_remove(library: Library) -> None:
    """Пункт «Удалить»: находит элементы и удаляет выбранный по номеру."""
    found = library.find(input("Название или его часть: "))
    # Показываем найденное и просим номер. Так пользователь видит, что именно
    # удаляет, и может отличить книгу «Солярис» от фильма «Солярис».
    print_numbered(found)
    number = ask_int("Номер для удаления (0 - отмена): ")
    if number == 0:
        print("Удаление отменено.")
        return
    if not 1 <= number <= len(found):
        raise ValueError("В списке нет элемента с таким номером.")

    # Пользователь считает с единицы, а индексы списка начинаются с нуля.
    media = found[number - 1]
    library.remove(media)
    print(f"Удалено: {media}")


def menu_show(library: Library) -> None:
    """Пункт «Показать все»: выводит весь каталог."""
    library.print_all()


def menu_statistics(library: Library) -> None:
    """Пункт «Статистика»: выводит количество элементов по типам."""
    for type_name, count in library.statistics().items():
        print(f"{type_name}: {count}")
    print(f"Всего: {len(library)}")


# Словарь связывает номер пункта с его названием и функцией. Чтобы добавить
# новый пункт, достаточно дописать сюда одну строку.
MENU = {
    "1": ("Добавить", menu_add),
    "2": ("Найти", menu_find),
    "3": ("Удалить", menu_remove),
    "4": ("Показать все", menu_show),
    "5": ("Статистика", menu_statistics),
}


def run_menu(library: Library) -> None:
    """Показывает меню в цикле, пока пользователь не выберет выход."""
    while True:
        print("\n=== МЕДИАТЕКА ===")
        for key, (name, _) in MENU.items():
            print(f"{key}. {name}")
        print("0. Выйти")

        choice = input("Выберите пункт: ").strip()
        if choice == "0":
            print("До свидания!")
            return
        if choice not in MENU:
            print("Такого пункта нет. Введите число от 0 до 5.")
            continue

        # Достаём функцию выбранного пункта и вызываем её. Название пункта
        # здесь не нужно, поэтому помещаем его в переменную с именем «_».
        _, action = MENU[choice]
        try:
            action(library)
        except MediaNotFound as error:
            # Наше исключение: искомого элемента нет.
            print(f"Не найдено: {error}")
        except ValueError as error:
            # Неверные данные: пустое название, год из будущего и так далее.
            print(f"Ошибка: {error}")
        # После ошибки программа не завершается, а снова показывает меню.


# ============================================================================
# 8. ЗАПУСК ПРОГРАММЫ
# ============================================================================

def add_examples(library: Library) -> None:
    """Добавляет несколько элементов, чтобы каталог не был пустым при запуске."""
    library.add(Book("Война и мир", 1869, "Лев Толстой", 1300))
    library.add(Book("Солярис", 1961, "Станислав Лем", 288))
    library.add(Film("Солярис", 1972, "Андрей Тарковский", 167))
    library.add(Game("Ведьмак 3: Дикая Охота", 2015, "CD Projekt RED", "PC"))


def main() -> None:
    """Точка входа: создаёт каталог и запускает меню."""
    # Каталог существует только внутри блока with. При выходе из блока
    # автоматически вызовется Library.__exit__().
    with Library() as library:
        add_examples(library)
        try:
            run_menu(library)
        except (EOFError, KeyboardInterrupt):
            # Пользователь нажал Ctrl+C или закрыл ввод (Ctrl+D, Ctrl+Z).
            # Завершаем работу спокойно, без текста системной ошибки.
            print("\nРабота завершена.")


# Условие истинно, только если файл запустили напрямую. Если его подключили
# через import (например, для тестов), меню само не запустится.
if __name__ == "__main__":
    main()
