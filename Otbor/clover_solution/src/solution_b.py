# Решение B: добавление случайной цветной метки в SDF-мир. Логика принятой версии сохранена.
import argparse
import random
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

# Создаёт XML-элемент с текстом и возвращает его для дальнейшего заполнения.
def add(parent, tag, text):
    element=ET.SubElement(parent, tag)
    element.text=text
    return element

# Основная функция: принимает исходный XML в bytes и необязательный целочисленный seed.
def generate(source, seed=None):
    # Сохраняем комментарии XML. Существующие модели, освещение и плагины не удаляем.
    parser=ET.XMLParser(target=ET.TreeBuilder(insert_comments=True))
    root=ET.fromstring(source, parser=parser)
    world=root.find('world')
    if world is None:
        raise ValueError('SDF must contain a world')

    # Ищем включение стандартной модели ArUco-поля; её Z нужен для высоты метки.
    board=next(
        (node for node in world.findall('include')
         if (node.findtext('uri') or '').strip().rstrip('/').endswith('/aruco_plane')),
        None,
    )
    if board is None:
        raise ValueError('standard world must include model://aruco_plane')
    board_pose=[float(v) for v in board.findtext('pose', '0 0 0 0 0 0').split()]

    # Отдельный генератор: одинаковый seed даёт одинаковые положение и цвет.
    # При None Python инициализирует его случайным образом.
    rng=random.Random(seed)
    # Диаметр по условию — 0.2 м. Толщина диска выбрана 1 см.
    radius=0.1
    thickness=0.01
    # Выбираем мировые X/Y внутри [-3, 0] с запасом на радиус диска.
    # Смещение include по X/Y повторно НЕ прибавляем.
    x=rng.uniform(-3.0+radius,-radius)
    y=rng.uniform(-3.0+radius,-radius)
    # Верх поля: -0.02 + 0.05/2 = 0.005 м.
    # Центр диска: 0.005 + 0.01/2 = 0.01 м; нижняя грань касается поля.
    z=board_pose[2]+0.025+thickness/2
    # SDF использует RGBA в диапазоне 0..1. Жёлтый: 1 1 0 1, то есть RGB 255,255,0.
    color=rng.choice(('1 0 0 1', '1 1 0 1', '0 0 1 1'))

    # Не допускаем совпадения имени новой модели с существующими именами.
    name='colored_marker'
    occupied={node.get('name') for node in world}
    while name in occupied:
        name+='_'
    model=ET.SubElement(world, 'model', name=name)
    add(model, 'static', 'true')
    add(model, 'pose', f'{x:.12g} {y:.12g} {z:.12g} 0 0 0')
    link=ET.SubElement(model, 'link', name='link')

    # Одинаковый цилиндр задаёт физическую геометрию collision и видимую visual.
    for tag in ('collision', 'visual'):
        part=ET.SubElement(link, tag, name=tag)
        geometry=ET.SubElement(part, 'geometry')
        cylinder=ET.SubElement(geometry, 'cylinder')
        add(cylinder, 'radius', str(radius))
        add(cylinder, 'length', str(thickness))
        if tag=='visual':
            add(part, 'cast_shadows', 'false')
            # Однотонный материал: цвет в ambient/diffuse, блики отключены.
            # PBR: неметаллическая шероховатая поверхность без карт текстур.
            material=ET.SubElement(part, 'material')
            add(material, 'ambient', color)
            add(material, 'diffuse', color)
            add(material, 'specular', '0 0 0 1')
            add(material, 'shininess', '0')
            metal=ET.SubElement(ET.SubElement(material, 'pbr'), 'metal')
            add(metal, 'metalness', '0')
            add(metal, 'roughness', '1')

    return ET.tostring(root, encoding='utf-8', xml_declaration=True)+b'\n'

# Интерфейс контеста: world_in.sdf в текущей папке, XML результата в stdout.
# Если именованного файла нет, поддерживается чтение из стандартного ввода.
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--seed', type=int, default=None)
    args=parser.parse_args()
    path=Path('world_in.sdf')
    source=path.read_bytes() if path.is_file() else sys.stdin.buffer.read()
    sys.stdout.buffer.write(generate(source, args.seed))

if __name__=='__main__':
    main()
