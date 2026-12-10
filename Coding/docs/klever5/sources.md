# Локальные источники и версии Clover2

## Происхождение данных

Главный источник для чтения без среды — русские исходники в `DocFull/docs-md/ru`. Английские страницы лежат в `DocFull/docs-md/en`. Пути с префиксом `DocFull/` отсчитываются от общего каталога `FSP-Pervenstvo/`. Из `Coding/` соседний каталог открывается как `../DocFull/`. Читай Markdown напрямую обычными средствами поиска.

| Что сверить | Страницы в локальном DocFull |
| --- | --- |
| Сигнатуры, методы, состояния и исключения | Обзор SDK (`DocFull/docs-md/ru/Programming/AutonomousFlight.md`), полёт и позиция (`DocFull/docs-md/ru/Programming/AutonomousFlight/Flight.md`) |
| Координаты, загрузка карты и обнаружение меток | Фреймы (`DocFull/docs-md/ru/Programming/Frames.md`), карта ArUco (`DocFull/docs-md/ru/Setup/RPi/ArucoMap.md`) |
| Где собрать и запустить симулятор | Установка (`DocFull/docs-md/ru/Simulator/Installation.md`), запуск (`DocFull/docs-md/ru/Simulator/Usage.md`) |
| Протоколы и инструменты ROS 2 | Ноды и интерфейсы (`DocFull/docs-md/ru/UsefulInformation/ROS2/Nodes.md`), команды (`DocFull/docs-md/ru/UsefulInformation/ROS2/Commands.md`), запуск бортовых компонентов (`DocFull/docs-md/ru/AboutProject/PackageDescription/Clover2Bringup.md`) |
| Периферия | Камера (`DocFull/docs-md/ru/Programming/AutonomousFlight/Camera.md`), LED (`DocFull/docs-md/ru/Programming/AutonomousFlight/LED.md`), дисплей (`DocFull/docs-md/ru/Programming/AutonomousFlight/Display.md`) |

## Как разрешать расхождения

1. **Есть целевая среда.** Смотри установленный Python-класс и код клиентов для поведения SDK. Имена, типы интерфейсов и наличие серверов устанавливай по активному ROS-графу. Для фреймов проверяй TF текущей конфигурации.
2. **Есть исходники целевой сборки.** Читай соответствующую реализацию. В корне каждого репозитория выполни `git describe --tags --always` и `git rev-parse HEAD`. Если сборка симулятора идёт из `clover2-dev`, проверь `repos/simulation_stable.yaml`. Манифест задаёт ревизии для импорта, а фактические ревизии определяются по исходникам, из которых собран установленный пакет.
3. **Есть только FSP-Pervenstvo.** Используй контракт из DocFull и пиши, какие свойства требуют проверки. Номер сборки HTML, когда он указан, относится к документации. Примеры из `Coding/scripts/` показывают, как написаны местные сценарии.

## Исходный код

Чтобы найти установленный класс Clover2 и его методы, используй проверку API (`ros2-diagnostics.md`). В файле класса ищи определения методов и делегирование клиентам. В исходниках уже подготовленного workspace можно искать из его корня:

```bash
rg -n 'class Clover2|class NavigationTask|def navigate(_wait)?\(' src
rg --files src | rg 'offboard_client\.py|gz_simple\.launch\.py|package\.xml'
```

Если `rg` не установлен, те же файлы можно искать через `find` и `grep`. Проверь путь импорта и prefix пакета, если есть несколько сборок.

## Подключение к Raspberry Pi

Если доступен терминал Raspberry Pi, проверяй версию Clover2 и ROS-граф непосредственно на борту. Имена интерфейсов и настройки могут отличаться от симулятора. Параметры подключения описаны в `DocFull/docs-md/ru/Setup/RPi/DroneConnection.md`, настройки компонентов — в `DocFull/docs-md/ru/Setup/RPi/DroneSettings.md`.
