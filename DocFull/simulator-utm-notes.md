# Клевер 5 в UTM — памятка по симулятору

Команды ниже выполняются **внутри гостевой Linux**. На Mac нужно только открыть UTM, запустить виртуальную машину и при необходимости выбрать общую папку. В готовом образе Clover2 рабочая область ROS 2 обычно находится в `~/clover2-dev`. Если образ ещё не импортирован, см. `docs-md/ru/Simulator/Installation/UTM.md`.

## Обычный запуск

Открой два терминала внутри одной виртуальной машины.

**Терминал A.** Подключи ROS 2 Jazzy и собранный workspace, затем запусти симулятор.

```bash
cd ~/clover2-dev
source /opt/ros/jazzy/setup.bash
source ./install/setup.bash
ros2 launch clover2_sim gz_simple.launch.py
```

Дождись появления модели в Gazebo. Оставь этот терминал открытым для логов Gazebo и PX4. Для остановки или перезапуска нажми в нём Ctrl+C и дождись завершения процессов.

**Терминал B.** Подключи то же окружение. Проверь импорт Clover2, ROS-граф и позицию модели.

```bash
cd ~/clover2-dev
source /opt/ros/jazzy/setup.bash
source ./install/setup.bash
python3 -c 'from clover2 import Clover2; print(Clover2)'
ros2 node list
ros2 action list -t
ros2 run tf2_ros tf2_echo odom base_link
```

Для сценария в системе карты отдельно проверь `ros2 run tf2_ros tf2_echo map base_link`. Заверши просмотр TF через Ctrl+C. Окно Gazebo может появиться раньше, чем PX4 и локализация будут готовы. До запуска полётного сценария проверь состояние в логах терминала A и наличие нужного action-сервера через `ros2 action info ИМЯ_ACTION`, подставив полное имя из списка.

Если общая папка содержит `Coding/` прямо в корне и смонтирована в `/mnt/nto`, из терминала B можно запустить примеры:

```bash
cd /mnt/nto/Coding
python3 docs/klever5/examples/read_telemetry.py --frame odom
python3 docs/klever5/examples/takeoff_and_land.py
```

Первый скрипт читает состояние и позу. Второй даёт виртуальной модели команду подъёма и затем запрашивает посадку. Если в UTM расшарена родительская папка, путь будет `/mnt/nto/FSP-Pervenstvo/Coding`.

## Как выбрать другой мир

Останови текущий симулятор. Посмотри параметры launch и имена установленных SDF-файлов.

```bash
ros2 launch clover2_sim gz_simple.launch.py --show-args
gz_sim_share="$(ros2 pkg prefix --share clover2_gz_sim)"
find "$gz_sim_share/worlds" -maxdepth 1 -name '*.sdf' -print
```

В проверенной реализации стандартный мир называется `clover2_aruco`. Если `--show-args` показывает аргумент `world`, передай имя существующего файла без пути и расширения `.sdf`. Например, стандартный мир можно выбрать явно:

```bash
ros2 launch clover2_sim gz_simple.launch.py world:=clover2_aruco
```

Для смены мира подставь другое имя из вывода `find`. Launch ищет файл в `worlds/` пакета `clover2_gz_sim` и передаёт имя мира при создании модели. [Загрузка SDF](https://raw.githubusercontent.com/klever-coex/clover2-sim/master/clover2_gz_sim/launch/sim.launch.py) · [Создание модели](https://raw.githubusercontent.com/klever-coex/clover2-sim/master/clover2_gz_sim/launch/spawn.launch.py)

### Как отредактировать свой мир

1. Найди исходный `clover2_aruco.sdf` командой `find ~/clover2-dev/src -name clover2_aruco.sdf -print`. Сделай копию рядом с ним, например `my_arena.sdf`.
2. В копии задай `<world name="my_arena">`, чтобы имя совпадало с именем файла и аргументом `world:=my_arena`. Поменяй нужные объекты, сохранив плагины и ресурсы, от которых зависит модель.
3. Если меняешь поле ArUco, сверь положения, ориентации, размеры и ID меток с YAML-картой. В просмотренном launch по умолчанию подставляется `simulation.yaml`. Выбор SDF сам по себе карту не меняет. [Настройка локализации в launch](https://raw.githubusercontent.com/klever-coex/clover2-sim/master/clover2_sim/launch/spawn.launch.py)
4. Установи новый SDF через сборку пакета. Затем проверь, что файл появился в установленном workspace.

```bash
cd ~/clover2-dev
source /opt/ros/jazzy/setup.bash
source ./install/setup.bash
colcon build --symlink-install --packages-select clover2_gz_sim
source ./install/setup.bash
ls "$(ros2 pkg prefix --share clover2_gz_sim)/worlds/my_arena.sdf"
ros2 launch clover2_sim gz_simple.launch.py world:=my_arena
```

Если образ содержит только установленные пакеты, для такой сборки нужны соответствующие исходники. При выборе уже установленного мира или правке обычного Python-скрипта в `Coding/` пересборка Clover2 не нужна. Пакет устанавливает каталог `worlds` вместе с моделями и конфигурацией. [Правила установки пакета](https://raw.githubusercontent.com/klever-coex/clover2-sim/master/clover2_gz_sim/CMakeLists.txt)

## Общая папка UTM

### Настройка на Mac

1. Выключи виртуальную машину. Открой её настройки в UTM, затем вкладку **Sharing**.
2. Выбери **VirtFS** для Linux-гостя на QEMU. Укажи каталог `FSP-Pervenstvo` на Mac. Для редактирования из Linux отключи **Read Only**, если он включён.
3. Сохрани настройки и запусти виртуальную машину. UTM передаёт каталог гостю с тегом `share` независимо от имени папки на Mac. [Настройки VirtFS в UTM](https://docs.getutm.app/settings-qemu/sharing/)

### Вариант 1. Обычное монтирование в Linux

```bash
cd ~
sudo mkdir -p /mnt/nto
sudo mount -t 9p -o trans=virtio,version=9p2000.L share /mnt/nto
```

Проверь, что в гостевой Linux видна именно общая папка, затем открой её в редакторе.

```bash
findmnt --mountpoint /mnt/nto
ls -ld /mnt/nto/Coding /mnt/nto/DocFull
```

### Вариант 2. Монтирование через bindfs для пользователя pi

Этот вариант пригодится, если папка видна, но пользователь Linux не может редактировать файлы из-за отображения владельца или группы. `/mnt/nto_raw` будет точкой подключения 9P, а `/mnt/nto` — тем же каталогом через bindfs с отображаемым владельцем и группой `pi`. Команда предполагает, что в Linux существуют пользователь и группа `pi`. Если в твоей VM используется другая учётная запись, посмотри значения через `id -un` и `id -gn` и подставь их. Для установки bindfs через apt нужен доступ к репозиториям или локальному зеркалу. Если bindfs уже установлен, строку с apt пропусти. [Руководство bindfs](https://bindfs.org/docs/bindfs.1.html)

Переход с первого варианта:

```bash
cd ~
sudo apt-get update && sudo apt-get install -y bindfs
sudo mkdir -p /mnt/nto_raw
sudo umount /mnt/nto
sudo mount -t 9p -o trans=virtio,version=9p2000.L,rw,access=any share /mnt/nto_raw
sudo bindfs -u pi -g pi /mnt/nto_raw /mnt/nto
```

Выполняй команды по порядку и остановись при ошибке. Если `/mnt/nto` ещё не существует, сначала создай его через `sudo mkdir -p /mnt/nto`. Если он уже не смонтирован, пропусти `umount`. Проверь обе точки через `findmnt --mountpoint /mnt/nto_raw` и `findmnt --mountpoint /mnt/nto`. Если запись по-прежнему недоступна, проверь **Read Only** в UTM и наличие прав на папку на Mac. Флаг `rw` в госте сам по себе эти ограничения не меняет.

Эти команды монтируют папку на текущий сеанс. После перезагрузки Linux повтори выбранное монтирование. При ручном отключении варианта с bindfs сначала выполни `sudo umount /mnt/nto`, затем `sudo umount /mnt/nto_raw`. Если получишь `target is busy`, выйди из папки во всех терминалах и закрой её в редакторе.

## Если что-то пошло не так

| Симптом | Что проверить |
| --- | --- |
| `ros2: command not found` | Терминал открыт внутри Linux. Проверь наличие `/opt/ros/jazzy/setup.bash` и подключи его. |
| Пакет `clover2_sim` не находится | Проверь `~/clover2-dev/install/setup.bash` и выполни `ros2 pkg prefix clover2_sim` после подключения workspace. |
| Gazebo показывает пустое или чёрное окно | Проверь вывод терминала A. Если твой образ поддерживает параметр `render_engine`, попробуй запуск с `render_engine:=ogre`. Также можно попробовать `CLOVER2_GZ_SIM_RENDER_ENGINE=ogre ros2 launch clover2_sim gz_simple.launch.py`. |
| Мир виден, но модели нет | Сверь имя в `<world name="…">` с аргументом `world:=…` и посмотри ошибки создания модели в терминале A. |
| Работает `odom`, но нет `map` | Проверь загруженную карту, распознавание меток и TF. Для мира со своим полем нужна подходящая карта. |
| QGroundControl не видит PX4 | В готовой VM открой QGroundControl из меню. Проверь, что PX4 запущен, а в QGroundControl включён `Autoconnect to UDP`. |
| `mount` сообщает, что `share` не найден | Выключи VM, проверь режим **VirtFS**, выбранный каталог и его доступность на Mac. Затем загрузи Linux и повтори mount. |
