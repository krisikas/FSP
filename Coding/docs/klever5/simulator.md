# Симулятор Clover2

Gazebo моделирует мир и датчики, PX4 SITL выполняет роль полётного контроллера, ROS 2 связывает эти компоненты со сценарием Clover2. Команды ниже рассчитаны на описанную производителем среду ROS 2 Jazzy.

## Выбор среды

| Хост | Вариант в документации | Что нужно иметь локально |
| --- | --- | --- |
| macOS, Apple Silicon | UTM | UTM и готовый Linux-образ Clover2 ARM64 в формате QCOW2 |
| Windows, Intel/AMD x86_64 | VMware Workstation Pro | VMware и готовый образ Clover2 в формате OVA |
| Linux | VS Code Dev Containers | Docker, Git, VS Code с Dev Containers, образ контейнера, исходники workspace и зависимости |

Для Mac проверь архитектуру через `uname -m`. Вариант ARM64 из инструкции рассчитан на Apple Silicon. Для другой архитектуры нужна совместимая Linux-среда. В FSP-Pervenstvo есть сценарии и документация. Образ, установленный симулятор и исходники `clover2-dev` готовятся отдельно. Образ Raspberry Pi предназначен для борта.

### UTM

При наличии готового образа в UTM 4.7 или новее выбери `Virtualize → Linux`, выдели от 4 ГБ ОЗУ и 2 ядер и включи аппаратное ускорение OpenGL. Оставь `Use Apple Virtualization` выключенным и в `Boot Image Type` выбери `Import existing drive`. Укажи ARM64 QCOW2. При попадании в UEFI Shell проверь подключение диска и `UEFI Boot`. Учётные данные берутся из описания образа. Подробности в `DocFull/docs-md/ru/Simulator/Installation/UTM.md`.

### VMware

Импортируй OVA через `File → Open`. В настройках процессора отключи вложенную виртуализацию, в настройках дисплея выдели от 1 ГБ видеопамяти. Запусти гостевую систему. Подробности в `DocFull/docs-md/ru/Simulator/Installation/VmWare.md`.

### Dev Container

Для офлайн-сборки нужны конфигурация `clover2-dev/.devcontainer/`, доступный Docker-образ и локальные исходники зависимостей со всеми подмодулями в `src/`. Убедись, что есть необходимые системные зависимости, а сборка и launch не пытаются скачивать дополнительные зависимости или ресурсы. Если есть рабочая VM, используй её уже собранное окружение.

При наличии архива Docker загрузи его через `docker load -i /путь/к/образу.tar`. Сверь имя и тег в `docker image ls` с конфигурацией Dev Container. Для запуска через VS Code открой `clover2-dev` и выбери `Dev Containers: Reopen in Container`. Вариант `universe-devel` стандартный, отдельный вариант NVIDIA рассчитан на настроенную систему с соответствующей видеокартой.

Команды первой сборки выполняй из корня `clover2-dev` внутри контейнера. Начинай сборку после проверки, что `colcon list` видит нужные пакеты.

```bash
source /opt/ros/jazzy/setup.bash
colcon list
colcon build --symlink-install
source ./install/setup.bash
ros2 pkg prefix clover2_sim
```

Перечень репозиториев для загрузки лежит в `repos/simulation_stable.yaml`. Команда `vcs import` из полной инструкции обращается к удалённым репозиториям. Если офлайн не хватает исходников или ресурсов, назови отсутствующий компонент или запроси готовую сборку. При одном лишь изменении сценария в `Coding/scripts/` пересборка Clover2 обычно не требуется. После правок пакетов или их сборочных файлов пересобери workspace и подключи `install/setup.bash` заново. Подробности в `DocFull/docs-md/ru/Simulator/Installation/DevContainer.md`.

## Сеанс работы с двумя терминалами

Оба терминала открываются **внутри** одной гостевой Linux или одного Dev Container. Проект `FSP-Pervenstvo` должен быть доступен там через общую папку, копию или смонтированный том. `clover2-dev` — отдельный workspace с собранными ROS-пакетами.

**Терминал A.** Для готовой VM:

```bash
cd ~/clover2-dev
source /opt/ros/jazzy/setup.bash
source ./install/setup.bash
ros2 launch clover2_sim gz_simple.launch.py
```

В Dev Container вместо `~/clover2-dev` перейди в его фактический корень. Если готовый образ уже подключает нужное окружение при открытии терминала, можно сразу проверить `ros2 pkg prefix clover2_sim` и запустить launch. Оставь терминал A открытым, пока работает симулятор. Для остановки нажми Ctrl+C в терминале A.

**Терминал B.** Из того же корня workspace подключи окружение и проверь зависимости сценария:

```bash
source /opt/ros/jazzy/setup.bash
source ./install/setup.bash
python3 -c 'from clover2 import Clover2; print(Clover2)'
ros2 node list
ros2 action list -t
ros2 run tf2_ros tf2_echo odom base_link
```

1. Импорт должен завершиться успешно. В графе найди соответствующие ноды. Если установленный SDK использует action для навигации, уточни его имя и проверь наличие сервера через `ros2 action info ИМЯ_ACTION`.
2. `tf2_echo` выводит трансформацию. Для сценария в `map` отдельно проверь `ros2 run tf2_ros tf2_echo map base_link`. Заверши просмотр через Ctrl+C. Подтверди по логам или состоянию модели, что PX4 запустился и получает оценку положения.
3. Для запуска сохранённого сценария из терминала B используй `python3 /путь/к/FSP-Pervenstvo/Coding/scripts/ИМЯ_ФАЙЛА.py`, подставив путь, который виден в этой Linux. Сверь поведение API по разделу «Навигация и версии API» в `python-sdk.md` и параметры сценария до запуска.

## Настройки запуска

```bash
ros2 launch clover2_sim gz_simple.launch.py --show-args
```

`--show-args` печатает настройки установленного launch и завершается. Сверь по выводу, доступен ли выбор мира и какой мир задан. При изменении мира проверь, что используемая карта совпадает с размещением меток. Если поддерживается аргумент `render_engine`, для проблем со старой графикой можно использовать `ros2 launch clover2_sim gz_simple.launch.py render_engine:=ogre`. В документации также указан вариант `CLOVER2_GZ_SIM_RENDER_ENGINE=ogre`.

QGroundControl показывает телеметрию PX4. В готовой VM он запускается из меню, а при работе в Dev Container документация предлагает запуск на хосте. Если телеметрии нет, проверь `Autoconnect to UDP` и доступность UDP между окружениями. Подробности в `DocFull/docs-md/ru/Simulator/Usage.md`.

## Не запускается или не летит

| Симптом | Что проверить первым |
| --- | --- |
| `ros2: command not found` | Терминал в целевой Linux и наличие `/opt/ros/jazzy/setup.bash`. |
| Не найден `clover2_sim` | Наличие `install/setup.bash`, успешность сборки и `ros2 pkg prefix clover2_sim` после подключения workspace. |
| Окно Gazebo чёрное или закрывается | Логи Gazebo, OpenGL и вариант `render_engine:=ogre`, если он доступен. |
| Окно есть, но ROS-граф пуст | Логи терминала A и настройки ROS (`ros2-diagnostics.md`) в обоих терминалах. |
| Цель отклонена или вызов ждёт | Наличие сервера соответствующего интерфейса, актуальный TF, состояние FCU и сообщение bridge. |
| Есть `odom`, отсутствует `map` | Мир, карту и ноды локализации по проверке TF (`frames-aruco.md`). |
