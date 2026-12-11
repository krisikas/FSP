# Клевер 5 в UTM — памятка по симулятору






tile_size = 640
stride = 480

img = cv2.imread("shelf.jpg")
h, w = img.shape[:2]

result = img.copy()
detector = cv2.QRCodeDetector()

for y in range(0, h, stride):
    for x in range(0, w, stride):
        tile = img[y:y+tile_size, x:x+tile_size]

        found, points = detector.detectMulti(tile)

        if found:
            for pts in points:
                pts = pts + np.array([x, y])
                pts = pts.astype(np.int32)

                cv2.polylines(
                    result, [pts], True, (0, 255, 0), 3
                )

cv2.imwrite("result.jpg", result)








gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

mask = cv2.inRange(gray, 0, 70)

kernel = cv2.getStructuringElement(
    cv2.MORPH_ELLIPSE, (9, 9)
)

mask = cv2.morphologyEx(
    mask, cv2.MORPH_CLOSE, kernel
)

mask = cv2.dilate(mask, kernel, iterations=1)

contours, _ = cv2.findContours(
    mask, cv2.RETR_EXTERNAL,
    cv2.CHAIN_APPROX_SIMPLE
)

for cnt in contours:
    if cv2.contourArea(cnt) > 500:
        x, y, w, h = cv2.boundingRect(cnt)
        cv2.rectangle(img, (x, y),
                      (x+w, y+h), (0, 255, 0), 2)







result = cv2.matchTemplate(
    gray, template, cv2.TM_CCOEFF_NORMED
)

_, score, _, location = cv2.minMaxLoc(result)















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





Квадрокоптер сложнее остальных объектов, потому что у него нет простой сплошной формы и характерного цвета. Тонкие лучи, пропеллеры и просветы между деталями делают обычную HSV-маску ненадёжной.

Я бы использовал гибридный подход: цветовые маски для простых объектов и отдельный детектор для квадрокоптера.

Простые объекты

HSV-маска + контуры.

Квадрокоптер

Геометрические признаки или нейросеть.

1. Без нейросети — морфология OpenCV

Если квадрокоптер чёрный, а фон полки светлый, можно сделать маску по яркости и объединить разрозненные части объекта через MORPH_CLOSE и dilate.

gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
mask = cv2.inRange(gray, 0, 70)
kernel = cv2.getStructuringElement(
    cv2.MORPH_ELLIPSE, (9, 9)
)
mask = cv2.morphologyEx(
    mask, cv2.MORPH_CLOSE, kernel
)
mask = cv2.dilate(mask, kernel, iterations=1)
contours, _ = cv2.findContours(
    mask, cv2.RETR_EXTERNAL,
    cv2.CHAIN_APPROX_SIMPLE
)
for cnt in contours:
    if cv2.contourArea(cnt) > 500:
        x, y, w, h = cv2.boundingRect(cnt)
        cv2.rectangle(img, (x, y),
                      (x+w, y+h), (0, 255, 0), 2)

Минус — будут захватываться тени и другие тёмные предметы. Порог яркости и размер ядра нужно подобрать под фотографию.

2. Template Matching

Если квадрокоптер всегда один и тот же, можно использовать его фотографию как шаблон.

result = cv2.matchTemplate(
    gray, template, cv2.TM_CCOEFF_NORMED
)
_, score, _, location = cv2.minMaxLoc(result)

Можно искать шаблон с разными углами поворота и масштабами. Хороший вариант, если камера и полки расположены фиксированно, а ракурс квадрокоптера меняется незначительно.

3. YOLO или YOLO-seg

Если положение и ракурс квадрокоптера постоянно меняются, проще обучить детектор на одном классе drone.

Причём если тебе нужны только координаты предмета, обычного YOLO с bounding box достаточно. Необязательно сегментировать каждый тонкий пропеллер.

Если нужна именно пиксельная маска, тогда YOLO-seg или SAM с достаточным разрешением изображения.

4. Какой пайплайн я бы сделал

Фотография полки

HSV

Утка, кружка, чайник, мяч

YOLO / CV

Квадрокоптер

QR Detector

QR-коды

Объединение координат объектов

Класс, bounding box, центр, номер полки

Ещё один очень простой вариант: если камера неподвижна и есть фотография пустых полок, можно использовать вычитание фона (cv2.absdiff). Тогда форма и цвет квадрокоптера практически не имеют значения, хотя изменения освещения могут мешать.

У тебя камера фотографирует полки всегда с одной и той же позиции или может перемещаться? От этого сильно зависит выбор алгоритма.















Если у тебя есть фотография полки с товарами и нужно найти на ней QR-коды, я бы начал с Python + OpenCV. Обучать нейросеть на первом этапе необязательно.

Важно разделять две задачи:

* Detection — найти координаты QR-кода на фотографии.
* Decoding — прочитать содержимое QR-кода.

На фотографиях полок вторая задача обычно сложнее из-за расстояния, бликов, перспективы и низкого разрешения.

1. OpenCV — самый простой вариант

pip install opencv-python
import cv2
import numpy as np
img = cv2.imread("shelf.jpg")
detector = cv2.QRCodeDetector()
found, points = detector.detectMulti(img)
if found:
    for pts in points:
        pts = pts.astype(np.int32)
        cv2.polylines(img, [pts], True, (0, 255, 0), 3)
        print(pts.tolist())
cv2.imwrite("result.jpg", img)

На выходе получишь координаты четырёх углов каждого найденного QR-кода и фотографию с обведёнными кодами.

Если нужно ещё и прочитать содержимое, используй detectAndDecodeMulti().

2. Если QR-коды мелкие — Sliding Window

Для фотографии целой полки я бы обязательно попробовал нарезку изображения на пересекающиеся участки (тайлы).

Разбиваем исходное изображение на участки с перекрытием, чтобы не потерять QR-коды на границах.

tile_size = 640
stride = 480
img = cv2.imread("shelf.jpg")
h, w = img.shape[:2]
result = img.copy()
detector = cv2.QRCodeDetector()
for y in range(0, h, stride):
    for x in range(0, w, stride):
        tile = img[y:y+tile_size, x:x+tile_size]
        found, points = detector.detectMulti(tile)
        if found:
            for pts in points:
                pts = pts + np.array([x, y])
                pts = pts.astype(np.int32)
                cv2.polylines(
                    result, [pts], True, (0, 255, 0), 3
                )
cv2.imwrite("result.jpg", result)

Для полноценного пайплайна ещё нужно удалять дубли детекций на пересекающихся тайлах, например через NMS.

3. Какие ещё есть модели и библиотеки

Метод	Особенности
OpenCV QRCodeDetector	Простой старт без обучения
WeChatQRCode	CNN-детектор и super-resolution для мелких QR
ZBar / pyzbar	Детекция и декодирование
ZXing-cpp	Детекция и декодирование
YOLO + SAHI	Поиск мелких объектов на больших фотографиях
YOLO-OBB	Детекция с повёрнутыми bounding box

У WeChatQRCode⁠￼ уже есть готовая модель детекции и модель увеличения разрешения QR-кодов. OpenCV Tutorials +1

4. Если делать production-решение

Я бы использовал следующий пайплайн:

graph TD
 A[Фото полки] --> B[Sliding Window]
 B --> C[YOLO QR Detector]
 C --> D[NMS]
 D --> E[Crop QR]
 E --> F[Perspective Correction]
 F --> G[ZXing / OpenCV]
 G --> H[Координаты и содержимое QR]

Так можно детектировать даже те QR-коды, которые невозможно прочитать из-за низкого качества изображения.

Скинь сюда фотографию полки, желательно в оригинальном разрешении. По ней можно будет оценить размер QR-кодов в пикселях и подобрать подходящий метод: классический CV, готовую нейросеть или YOLO с тайлингом. Пока без самой фотографии оптимальный метод определить сложно.