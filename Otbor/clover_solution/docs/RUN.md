# Запуск и изменения симулятора

## Среда

Фактический запуск: Mac Apple Silicon → UTM 5.0.8 → готовый образ `simulator-arm64-0.1.0-dev.0+e6d0dad.qcow2`. Для VM рекомендованы 8 ГБ ОЗУ, 4 ядра и hardware OpenGL acceleration. При импорте ARM64 QCOW2 выбран Virtualize → Linux, Use Apple Virtualization выключен. На образе уже находились ROS 2 Jazzy, Gazebo, PX4, Clover2, OpenCV, NumPy и cv_bridge. Python в Linux — 3.12.3.

Внешние ресурсы:

- https://clover2.klever-doc.tech/ru/Simulator/Installation/UTM.html
- https://clover2.klever-doc.tech/ru/Simulator/Usage.html
- https://github.com/klever-coex/clover2-sim
- https://github.com/klever-coex/clover2
- https://clover2.klever-doc.tech/ru/Programming/AutonomousFlight/Flight.html
- https://clover2.klever-doc.tech/ru/Programming/AutonomousFlight/Camera.html

Ниже все команды выполняются **в терминале Linux**, от пользователя pi, если не написано иное. Предполагается, что этот комплект распакован в `/home/pi/clover_solution` (внешний ZIP содержит каталог clover_solution). Большой образ VM и сторонние репозитории в архив не включены.

## 1. Рекордер

Для выполненного полёта пользователь установил официальный пакет `ros-jazzy-fsp-bag-recorder` версии `0.1.6-0noble` для ARM64. На использованной VM он уже установлен; повторно скачивать не требуется.

На чистой VM взять полный URL пакета соответствующей архитектуры из оригинального условия/страницы поставщика, сохранить в `/tmp/fsp-bag-recorder.deb` и установить:

```bash
sudo apt install /tmp/fsp-bag-recorder.deb
sudo systemctl status fsp-bag-recorder.service
source /opt/ros/jazzy/setup.bash
ros2 service type /fsp/bag/start
ros2 service type /fsp/bag/stop
```

Оба сервиса должны иметь тип `std_srvs/srv/Trigger`. Штатная служба должна быть active (running); если установлена, но остановлена, выполнить `sudo systemctl start fsp-bag-recorder.service`.

Конфигурация находится в `/etc/fsp-bag-recorder/recorder.yaml`; снимок её значений — `docs/recorder.yaml`. При выполненном полёте её не меняли. В частности, world=clover2_aruco, yaw=π, offset=[0,0], marker_name пустой, owner_timeout=3 с. Выходные ZIP сохраняются в `/var/lib/fsp-bag-recorder/bags`.

## 2. Что изменили в репозитории

Рабочий каталог VM: `/home/pi/clover2-dev`.

Репозиторий симулятора: `/home/pi/clover2-dev/src/clover2-sim`.

Изначально он находился на detached HEAD `2b2bd57` («add web_video_server run»). Получили ветку move-map, переключились на неё и пересобрали только `clover2_gz_sim` и `clover2_sim`. Использованная вершина move-map: `4fa379d27b139aebc9d09cb4c3df2ddb8e7de607`.

Для повторения на чистом репозитории:

```bash
cd /home/pi/clover2-dev/src/clover2-sim
git status --short
git fetch origin move-map
git switch move-map
cd /home/pi/clover2-dev
source /opt/ros/jazzy/setup.bash
source install/setup.bash
colcon build --symlink-install --packages-select clover2_gz_sim clover2_sim --executor sequential
source install/setup.bash
```

Если локальной ветки move-map ещё нет, вместо `git switch move-map` использовать `git switch -c move-map --track origin/move-map`. При своих незакоммиченных изменениях сначала сохранить их: приведённые команды не предусматривают принудительного удаления правок. Исторический сценарий в `historical/prepare_c_vm.sh` использовал switch -C для тогдашнего подготовленного состояния; это не рекомендация сбрасывать существующую ветку на любой VM.

PX4, его предварительно собранные бинарники, прошивку, контрольные проверки армирования и код пакетов Clover2 для решения задачи не изменяли.

## 3. Изменения мира и резервная копия

Рабочая папка решения в использованной VM: `/home/pi/clover2-dev/contest_c`.

Резервная копия исходного мира: `/home/pi/clover2-dev/contest_c/clover2_aruco.original.sdf`.

Метка была добавлена в файл:

```text
/home/pi/clover2-dev/install/clover2_gz_sim/share/clover2_gz_sim/worlds/clover2_aruco.sdf
```

В сборке с symlink-install его реальный путь:

```text
/home/pi/clover2-dev/src/clover2-sim/clover2_gz_sim/worlds/clover2_aruco.sdf
```

Изменение только добавляет static model colored_marker: pose `-1.10960496432 -2.82996988538 0.01 0 0 0`, cylinder radius 0.1, length 0.01, жёлтый матовый материал. Имя самого world сохранено `clover2_aruco`, чтобы совпадать с настройками рекордера и запуском дрона.

В архиве находятся оригиналы master/move-map и результат генерации из move-map. Модель поля и текстуры используются из пакета симулятора; собственные текстуры для метки не создавались.

### Подготовить тот же мир из комплекта

Остановить ранее запущенный Gazebo через Ctrl+C в его терминале. Затем:

```bash
source /opt/ros/jazzy/setup.bash
source /home/pi/clover2-dev/install/setup.bash
mkdir -p /home/pi/clover2-dev/contest_c
cd /home/pi/clover2-dev/contest_c
SIM_WORLD_DIR="$(ros2 pkg prefix --share clover2_gz_sim)/worlds"
# Сохранить текущее состояние отдельно; исходный комплектный мир уже есть в архиве.
cp -n "$SIM_WORLD_DIR/clover2_aruco.sdf" clover2_aruco.before-package.sdf
cp /home/pi/clover_solution/worlds/clover2_aruco.move-map.original.sdf world_in.sdf
python3 /home/pi/clover_solution/src/solution_b.py --seed 42 > world_out.sdf
cp world_out.sdf "$SIM_WORLD_DIR/clover2_aruco.sdf"
```

Вместо генерации можно скопировать `worlds/clover2_aruco.seed42.sdf` из комплекта в тот же файл. Не нужно делать обе операции подряд. Нельзя брать уже дополненный мир за новый world_in.sdf — получится вторая метка.

Для возврата к чистому move-map миру после завершения работы:

```bash
cp /home/pi/clover_solution/worlds/clover2_aruco.move-map.original.sdf "$SIM_WORLD_DIR/clover2_aruco.sdf"
```

Переменную SIM_WORLD_DIR нужно заново задать, если открыт новый терминал. Восстановление не нужно перед выполнением C: оно удалит метку из следующего запуска.

## 4. Запустить симулятор

В первом терминале:

```bash
source /opt/ros/jazzy/setup.bash
source /home/pi/clover2-dev/install/setup.bash
export CLOVER2_GZ_SIM_RENDER_ENGINE=ogre
ros2 launch clover2_sim gz_simple.launch.py
```

Используется Ogre1 — вариант для совместимости графики UTM. Переменная задана только в окружении запуска, глобальные настройки .bashrc не менялись. В фактическом автоматическом запуске дополнительно задавались DISPLAY=:0, XAUTHORITY=/home/pi/.Xauthority, XDG_RUNTIME_DIR=/run/user/1000 и адрес пользовательского D-Bus: это нужно для запуска GUI из фоновой службы; в обычном терминале рабочего стола эти переменные уже доступны.

Не заменяйте аргумент world на имя произвольного файла без согласования: launch использует его и как имя файла, и для создания модели в мире, а рекордер ожидает clover2_aruco.

Дождаться запуска PX4 и готовности к взлёту. На земле камера видит увеличенный фрагмент ArUco, поэтому отсутствие связи map → base_link до подъёма само по себе не означает поломку. Миссия сначала использует odom/base_link, затем ждёт map после взлёта.

## 5. Запустить миссию и получить ZIP

Во втором терминале:

```bash
source /opt/ros/jazzy/setup.bash
source /home/pi/clover2-dev/install/setup.bash
python3 -u /home/pi/clover_solution/src/mission_c.py --marker-x 1.10960496432 --marker-y 2.82996988538 --height 1.0
```

Координаты соответствуют только комплектному миру seed 42 и проверенному преобразованию map. При другом seed или карте их требуется пересчитать и проверить. Программа использует NumPy, OpenCV, Clover2, cv_bridge, rclpy, std_msgs и std_srvs из среды ROS. Это симуляционная миссия; настройка реального дрона в комплект не входит.

Программа сама вызывает start/stop рекордера из своей ноды: вручную начинать отдельную запись перед запуском не требуется. После успеха появляется `Recorder ZIP: /var/lib/fsp-bag-recorder/bags/...zip`. В контест отправлять этот ZIP целиком.

Уже выполненная запись находится в комплекте: `artifacts/C_flight.zip`. Для неё повторный полёт не нужен. При переносе двоичная копия ZIP не должна изменяться; контрольная сумма указана в SOLUTION.md.

## 6. Как осуществлялся автоматический запуск

Использовался встроенный агент UTM, без добавления SSH-доступа. Mac запускал `/Applications/UTM.app/Contents/MacOS/utmctl`; Linux VM имела UUID `61F1F747-7CC3-4CE6-95EB-98123C5EA8F7`. На другой установке UUID нужно получить через `utmctl list`, прежний UUID не является универсальным.

Файлы передавались через `utmctl file push`, логи и оригинальный ZIP читались через `file pull`. Фоновые процессы запускались systemd-run от пользователя pi. Имена временных служб: codex-c-prepare, codex-c-sim, codex-c-preflight, codex-c-camera и codex-c-mission. Они не добавлялись как постоянные автозапускаемые службы.

Исторические скрипты ожидают файлы `/tmp/codex_solution_b.py`, `/tmp/codex_mission_c.py`, `/tmp/codex_c_runner.py` и папку contest_c. В архиве сохранены их исходники для полноты истории; для воспроизведения достаточно обычных команд из разделов 1–5. Все параметры GUI и абсолютные пути в этих скриптах относятся к использованному образу.

После успешной посадки, остановки записи и копирования ZIP временная служба codex-c-sim была остановлена. Linux VM осталась запущенной, fsp-bag-recorder.service — работающей. Это состояние на конец выполненного запуска 14.11.2026, а не повторная проверка текущего состояния машины.

## 7. Проверки без повторного полёта

```bash
# На Mac или Linux с установленными NumPy/OpenCV; ROS для mock-тестов не нужен.
cd /home/pi/clover_solution
python3 -B tests/test_mission_c.py
```

Локальные тесты используют подставные объекты ROS и синтетические изображения. Успешный реальный полёт отдельно подтверждён сохранённым журналом и исходным ZIP. Артефакт контеста не пересобирался и не редактировался при подготовке этого комплекта.
