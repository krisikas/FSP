# Гонки дронов: последняя разработанная версия решения (v7).
# Комментарии добавлены для разбора; исполняемая логика совпадает с original_solution.py.
# Общая схема: опорные точки -> сплайн -> StaticChecker -> пробный полёт -> улучшение.
# Подробные математические объяснения и команды запуска находятся в SOLUTION.md и RUN_SIMULATOR.md.
# Исходники мира, контроллера и проверяющего в framework/ сохранены без изменений.

from __future__ import annotations

import logging
import time

import numpy as np
from scipy.interpolate import make_interp_spline

from clover2gym import Trajectory
from clover2gym.tasks.spec import MotionPlanningTask
from clover2gym.validation.static import StaticChecker

# Параметры поисковой эвристики, а не ограничения из условия.
# 42 секунды — мягкий бюджет: текущий полёт не прерывается по таймеру.
# После основного поиска предусмотрена отдельная контрольная перепроверка.
SEARCH_SECONDS=42.0
# Порог числа симуляций в начальном поиске скорости.
MAX_ROLLOUTS=20
# Дополнительные пороги следующих стадий; далее limit наращивается.
# Статически недопустимые кандидаты в число полётов не входят.
REFINE_ROLLOUTS=12
EXTRA_ROLLOUTS=16
LOCAL_ROLLOUTS=16
FINAL_ROLLOUTS=48
# Собственный верхний предел пробного темпа; дополнительно учитывается v_max.
MAX_CRUISE=16.0

# Расстояние от point вдоль direction до внутренней границы арены.
# Возвращается неотрицательный скаляр. Вызывается для единичных нормалей ворот.
def _ray_room(task, point, direction):
    # Отступаем от стен на 3 см и отдельно учитываем минимальную высоту.
    # copy нужен, чтобы не изменять task.arena.min.
    lower=np.asarray(task.arena.min, dtype=float).copy()+0.03
    lower[2]=max(lower[2], task.constraints.z_min+0.03)
    upper=np.asarray(task.arena.max, dtype=float)-0.03
    room=np.inf
    # Для каждой непараллельной оси находим параметр пересечения луча
    # с соответствующей гранью. Самое раннее пересечение ограничивает луч.
    for j in range(3):
        if direction[j]>1e-10:
            room=min(room, (upper[j]-point[j])/direction[j])
        elif direction[j]<-1e-10:
            room=min(room, (lower[j]-point[j])/direction[j])
    return max(0.0, float(room))

# Строим опорные точки, ещё без временной параметризации.
# shoulders=False: старт, центры ворот, точка после финиша.
# shoulders=True: дополнительно короткие подходы и выходы вдоль normal.
# shoulders='baseline': только подходы и выходы, без самих центров.
def _waypoints(task, shoulders):
    points=[np.asarray(task.start_pos, dtype=float)]
    # Список соседних центров нужен для адаптации длины подхода к расстояниям.
    centers=[task.start_pos]+[g.center for g in task.gates]
    for i, gate in enumerate(task.gates):
        if shoulders:
            # У близких ворот уменьшаем плечи, чтобы не создавать лишние петли.
            previous=float(np.linalg.norm(gate.center-centers[i]))
            following=(
                float(np.linalg.norm(task.gates[i+1].center-gate.center))
                if i+1<len(task.gates) else previous
            )
            reach=(
                1.5 if shoulders=="baseline"
                else min(1.2, 0.22*min(previous, following))
            )
            # Плечи дополнительно ограничены доступным местом перед и после ворот.
            # Это предварительная геометрическая эвристика; сплайн ещё проверит StaticChecker.
            before=min(reach, 0.8*_ray_room(task, gate.center,-gate.normal))
            after=min(reach, 0.8*_ray_room(task, gate.center, gate.normal))
            if before>0.02:
                points.append(gate.center-before*gate.normal)
        if shoulders!="baseline":
            points.append(gate.center)
        if shoulders and after>0.02:
            points.append(gate.center+after*gate.normal)

    # После последних ворот нужен участок продолжения; его длина не больше 3 м.
    last=task.gates[-1]
    length=min(3.0, 0.85*_ray_room(task, last.center, last.normal))
    if shoulders:
        # Конечный узел должен лежать дальше последней точки выхода.
        # Полную проверку границ всё равно выполняет штатный проверяющий.
        length=max(length, after+0.01)
    if length<=1e-5:
        raise ValueError("No room ")
    points.append(last.center+last.normal*length)

    # Последовательные совпадающие точки удаляем: для них нельзя надёжно
    # назначить разные узлы интерполяции по длине сегмента.
    clean=[points[0]]
    for point in points[1:]:
        if np.linalg.norm(point-clean[-1])>1e-6:
            clean.append(point)
    return np.asarray(clean)

# Первичная параметризация: длительность сегмента равна длине / speed.
# Здесь speed — параметр распределения времени, а не постоянная скорость дрона.
def _trajectory(task, points, speed, degree):
    distances=np.linalg.norm(np.diff(points, axis=0), axis=1)
    durations=distances/speed
    # На первом участке оставляем больше времени на разгон из покоя.
    durations[0]*=2.0
    # На последнем участке оставляем запас времени для продолжения после ворот.
    # Фактическую величину хвоста затем проверяет StaticChecker.
    durations[-1]=max(
        2.0*durations[-1], task.timing.tail_after_last_gate+0.12
    )
    return _timed(task, points, durations, degree)

# Строим Trajectory по точкам (M,3) и длительностям (M-1,).
# Возвращаем None при заведомом нарушении длительности или числа отсчётов.
def _timed(task, points, durations, degree, free_end=False):
    # Шаг отсчётов не превышает ни лимита задачи, ни 0,01 секунды.
    dt=min(float(task.timing.dt_max), 0.01)
    # Привязываем каждый сегмент к целому числу отсчётов, минимум к двум.
    # Так узлы исходного сплайна совпадают с сеткой возвращаемого массива.
    steps=np.maximum(2, np.rint(durations/dt)).astype(np.int64)
    # Время первого узла равно нулю; остальные времена — накопленная сумма.
    knots=np.concatenate(([0], np.cumsum(steps)))*dt
    if knots[-1]>task.timing.t_max+1e-9:
        return None
    if int(steps.sum())+1>1_000_000:
        return None
    zero=np.zeros(3)
    # Кубический сплайн имеет нулевую стартовую скорость.
    # Квинтический дополнительно имеет нулевое стартовое ускорение.
    boundary=[(1, zero)] if degree==3 else [(1, zero), (2, zero)]
    finish=boundary
    # Пробный режим свободной конечной скорости: на конце задаём нулевое
    # ускорение, а у квинтического — ещё и нулевой рывок. Физика не меняется.
    if free_end:
        finish=[(2, zero)] if degree==3 else [(2, zero), (3, zero)]
    curve=make_interp_spline(
        knots, points, k=degree, bc_type=(boundary, finish), axis=0
    )
    sample_times=np.arange(int(steps.sum())+1)*dt
    # Фреймворку передаём только равномерные позиции и dt. Он заново
    # восстановит из них свой кубический сплайн для проверки и управления.
    return Trajectory(curve(sample_times), dt)

# Совместная нелинейная оптимизация точек прохода и времён методом SLSQP.
# Применяется к маршруту 'старт + по одной точке на ворота + финишный узел'.
# Возвращает пару (points, durations) либо None, если подходящий вариант не найден.
def _continuous(task, points, durations, degree, ending, budget=6, jerk=160):
    from scipy.optimize import minimize
    from clover2gym.util.geometry import gate_frame
    # Ограничиваем размер численной задачи и пропускаем её при нехватке времени.
    if len(task.gates)>32 or budget<0.05:
        return None
    n=len(durations)
    k=len(task.gates)
    if len(points)!=k+2:
        return None
    start=time.perf_counter()
    # frames[k] содержит два ортонормированных вектора в плоскости ворот.
    # Через них задаём смещение точки прохода, не уходя из плоскости.
    frames=np.array([np.array(gate_frame(g)[:2]) for g in task.gates])
    # Используем круг, вписанный в проём, и дополнительный запас 18 см.
    # Это консервативная область для прямоугольных ворот. Нижний численный
    # порог 2 см не гарантирует проходимость очень маленьких ворот — её проверят позже.
    radius=np.array([max(0.02,g.opening_radius-task.constraints.gate_margin-0.18) for g in task.gates])
    centers=np.array([g.center for g in task.gates])
    offsets=np.einsum('kij,kj->ki',frames,points[1:-1]-centers)/radius[:,None]
    # Переменные x: сначала логарифмы длительностей, затем по два
    # нормированных смещения на каждые ворота. exp гарантирует положительное время.
    x0=np.r_[np.log(durations), offsets.ravel()]
    zero=np.zeros(3)
    boundary=[(1,zero)] if degree==3 else [(1,zero),(2,zero)]
    finish=boundary if not ending else ([(2,zero)] if degree==3 else [(2,zero),(3,zero)])
    # Ограничения оптимизатора проверяются в 9 точках каждого сегмента.
    # Это приближённая сетка, поэтому результат обязательно проверяется целиком.
    fraction=np.linspace(0,1,9)
    cons=task.constraints
    lower=np.maximum(task.arena.min, [task.arena.min[0],task.arena.min[1],cons.z_min])+0.01
    upper=task.arena.max-0.01
    # Переводим вектор оптимизатора в физические длительности и мировые координаты.
    def decode(x):
        d=np.exp(x[:n]); p=points.copy()
        uv=x[n:].reshape(k,2)
        # Векторизованная формула: center + radius*(u_coord*u_axis + v_coord*v_axis).
        # Старт и конечный узел остаются исходными.
        p[1:-1]=centers+np.einsum('ki,kij->kj',uv*radius[:,None],frames)
        return p,d,uv
    # SLSQP может несколько раз запросить ограничения для одного x.
    # Кэш хранит только последний вектор и его значения, без истории полётов.
    cached=[None,None]
    # SLSQP считает неравенство выполненным, если его значение >= 0.
    def constraints(x):
        if cached[0] is not None and np.array_equal(x,cached[0]): return cached[1]
        p,d,uv=decode(x)
        t=np.r_[0,np.cumsum(d)]
        curve=make_interp_spline(t,p,k=degree,bc_type=(boundary,finish),axis=0)
        ts=(t[:-1,None]+d[:,None]*fraction).ravel()
        pos=curve(ts); vel=curve(ts,1); acc=curve(ts,2); j=curve(ts,3)
        # u = a - g — удельная тяга; гравитация направлена вниз.
        # Лимит a_max относится к норме u, а не просто к норме ускорения a.
        u=acc+[0,0,9.8]
        unorm=np.linalg.norm(u,axis=1)
        # Внутри оптимизатора дополнительно ограничиваем наклон 85 градусами.
        # Это собственное консервативное ограничение, не изменение условия.
        tilt=np.cos(np.radians(min(cons.tilt_max_deg,85)))
        # Вектор неравенств: скорость, удельная тяга, наклон, рывок,
        # границы арены, круг допустимых смещений и полная длительность.
        # Коэффициенты 0,98 и 0,97 оставляют небольшой численный запас.
        values=np.r_[
            1-np.sum(vel*vel,axis=1)/(cons.v_max*.98)**2,
            1-np.sum(u*u,axis=1)/(cons.a_max*.98)**2,
            (u[:,2]-tilt*unorm)/9.8,
            1-np.sum(j*j,axis=1)/min(jerk,cons.j_max*.97)**2,
            (pos-lower).ravel(),(upper-pos).ravel(),
            1-np.sum(uv*uv,axis=1),
            (task.timing.t_max-d.sum())/task.timing.t_max]
        cached[:]=[x.copy(),values]
        return values
    # Минимизируем время до узла последних ворот: последний сегмент-хвост
    # в сумму не входит. Малый штраф 0,002 удерживает смещения от лишнего роста.
    def objective(x):
        return np.exp(x[:n-1]).sum()+0.002*np.sum(x[n:]**2)
    # Отдельно сохраняем лучшее почти допустимое приближение, найденное
    # до остановки оптимизатора. Исходный x0 сам по себе ещё не объявляется допустимым.
    best=[x0.copy(),np.inf]
    class Stop(Exception): pass
    # После итерации сохраняем хороший вариант и проверяем мягкий таймер.
    # Допуск -0,002 относится только к численной оптимизации; штатная проверка строже.
    def callback(x):
        if constraints(x).min()>-0.002 and objective(x)<best[1]: best[:]=[x.copy(),objective(x)]
        if time.perf_counter()-start>budget: raise Stop()
    # Границы переменных заданы для логарифмов длительностей, а не для самих секунд.
    bounds=[(np.log(.06),np.log(max(8,float(d)*2))) for d in durations]
    # На хвост отводится от обязательного времени + 0,15 с до 3 секунд.
    bounds[-1]=(np.log(task.timing.tail_after_last_gate+.15),np.log(3.0))
    bounds+=[(-1,1)]*(2*k)
    try:
        # До 55 итераций SLSQP с численным дифференцированием.
        # Даже успешный статус SLSQP не заменяет StaticChecker и физический полёт.
        result=minimize(objective,x0,method='SLSQP',bounds=bounds,constraints={'type':'ineq','fun':constraints},callback=callback,options={'maxiter':55,'ftol':1e-3,'eps':2e-4})
        callback(result.x)
    except (Stop, ValueError, np.linalg.LinAlgError): pass
    if not np.isfinite(best[1]): return None
    p,d,uv=decode(best[0])
    return p,d

# Основная функция для проверяющего. Вход уже содержит всю трассу.
# Результат — лучший найденный Trajectory, а не команды мотором или YAML.
def solve(task: MotionPlanningTask)->Trajectory:
    import pybullet as pb
    from clover2gym.sim.rollout import _run, load_drone
    from clover2gym.sim.world import RaceWorld

    started=time.perf_counter()
    deadline=started+SEARCH_SECONDS
    checker=StaticChecker(task)
    best=None
    # История улучшений: сохраняем первый успех и до четырёх последних.
    # Она нужна для независимой перепроверки и запасного ответа.
    history=[]
    best_data=None
    best_lap=np.inf
    attempts=0
    tested={}
    world=None
    initial=None
    drone=None
    # Сначала пробуем сплайны через центры, затем запасные маршруты с плечами.
    families=[(False, 3), (False, 5), ("baseline", 3), (True, 5), (True, 3)]

    # Локальная обёртка над штатной _run: переиспользуем один мир DIRECT.
    # Аргумент gui оставлен для удобства вызовов, но внутренние попытки всегда без окна.
    # Контроллер, частота физики, столкновения и правила прохождения не меняются.
    def rollout(task, trajectory, gui=False, keep_log=False):
        nonlocal world, initial, drone
        if world is None:
            drone=load_drone(task.drone)
            world=RaceWorld(task, drone, gui=False)
            # Сохраняем исходную сцену сразу после создания, до первого шага полёта.
            initial=pb.saveState(physicsClientId=world.client)
        # Перед каждым кандидатом возвращаем начальные положения и скорости тел.
        pb.restoreState(stateId=initial, physicsClientId=world.client)
        # Те же параметры, что у обычного rollout без GUI: extra_time=3 с,
        # controller=None (штатный контроллер создаётся заново), чистые нарушения и статистика.
        result=_run(task, trajectory, world, drone, False, 3.0, None, [], {}, True)
        # Большие массивы телеметрии нужны только для коррекции плана в learn.
        # В обычном переборе сразу освобождаем их; отчёт и время остаются.
        if not keep_log:
            result.log.clear()
        return result

    logger=logging.getLogger("clover2gym.sim.rollout")
    # На время перебора скрываем предупреждения о неудачных пробах.
    # Это влияет только на журнал, не на физику и не на результат проверок.
    old_disabled=logger.disabled
    logger.disabled=True
    try:
        for shoulders, degree in families:
            if time.perf_counter()>=deadline or attempts>=MAX_ROLLOUTS:
                break

            # Если уже найден маршрут через центры, дорогие запасные семейства не нужны.
            if shoulders and best is not None:
                break
            points=_waypoints(task, shoulders)
            distances=np.linalg.norm(np.diff(points, axis=0), axis=1)
            min_speed=max(
                0.6,
                1.08*(distances.sum()+distances[0]+distances[-1])
                /task.timing.t_max,
            )
            max_speed=min(MAX_CRUISE, float(task.constraints.v_max))
            if min_speed>max_speed:
                continue

            # Одна проба темпа: построение -> статическая проверка -> полёт.
            # True/False означают успех/неудачу, None — исчерпание бюджета.
            def attempt(speed):
                nonlocal best, best_lap, best_data, attempts
                speed=float(np.clip(speed, min_speed, max_speed))
                key=(shoulders, degree, round(speed, 5))
                if key in tested:
                    return tested[key]
                if attempts>=MAX_ROLLOUTS or time.perf_counter()>=deadline:
                    return None
                trajectory=_trajectory(task, points, speed, degree)
                # Ни один новый кандидат не отправляется в физику до штатной статической проверки.
                if trajectory is None or not checker.check(trajectory).ok:
                    tested[key]=False
                    return False
                attempts+=1
                result=rollout(task, trajectory, gui=False)
                success=bool(result.report.ok and result.lap_time is not None)
                tested[key]=success
                if success and result.lap_time<best_lap:
                    best, best_lap=trajectory, float(result.lap_time)
                    # Сохраняем только улучшения фактического времени, не планового времени.
                    history.append((best_lap,best))
                    if len(history)>5:
                        # Удаляем самый старый промежуточный успех, сохраняя первый запасной.
                        del history[1]
                    best_data=(points.copy(), speed, degree, shoulders)
                return success

            # Начинаем с умеренного темпа 6 м/с; при неудаче пробуем более медленные значения.
            seed=float(np.clip(6.0, min_speed, max_speed))
            feasible=None
            failed_above=None
            for speed in (seed, max(min_speed, seed*0.7),
                          max(min_speed, seed*0.45), min_speed):
                result=attempt(speed)
                if result is None:
                    break
                if result:
                    feasible=speed
                    break
                failed_above=speed
            if feasible is None:
                continue

            low=feasible
            high=failed_above if failed_above is not None else max_speed
            if failed_above is None:
                # Повышаем темп шагами по 2 м/с до первой неудачи.
                for speed in np.arange(low+2.0, max_speed+2.0, 2.0):
                    speed=min(float(speed), max_speed)
                    result=attempt(speed)
                    if result is None:
                        break
                    if not result:
                        high=speed
                        break
                    low=speed
                    if speed>=max_speed:
                        high=speed
                        break
            # Три уточнения локальной границы успеха. Глобальная монотонность
            # проходимости по темпу не предполагается и не доказывается.
            for _ in range(3):
                if high-low<0.10:
                    break
                mid=(low+high)/2.0
                result=attempt(mid)
                if result is None:
                    break
                if result:
                    low=mid
                else:
                    high=mid

        if best_data is not None:
            points, speed, degree, shoulders=best_data
            distances=np.linalg.norm(np.diff(points, axis=0), axis=1)
            durations=distances/speed
            # На первом участке оставляем больше времени на разгон из покоя.
            durations[0]*=2.0
            durations[-1]=max(2.0*durations[-1], task.timing.tail_after_last_gate+0.12)
            tuned_points=points.copy()
            tuned_times=durations.copy()
            tuned_ending=False
            # Кэш кандидатов после округления к сетке: одинаковые точки, времена,
            # степень и граничные условия дают ту же траекторию.
            seen=set()

            # Общий проверяющий для локальных улучшений. Хранит лучший план
            # и обновляет снимки его геометрии, времён и конечных условий.
            def refine(candidate_points, d, limit, ending=None):
                nonlocal best, best_lap, attempts, tuned_points, tuned_times, tuned_ending
                if attempts>=limit or time.perf_counter()>=deadline:
                    return None
                d=d.copy()
                d[-1]=max(d[-1], task.timing.tail_after_last_gate+0.12)
                if ending is None:
                    ending=tuned_ending
                # Шаг отсчётов не превышает ни лимита задачи, ни 0,01 секунды.
                dt=min(float(task.timing.dt_max), 0.01)
                steps=np.maximum(2, np.rint(d/dt)).astype(np.int64)
                # Ключ зависит от целых steps, потому что _timed округляет длительности.
                # Это пропускает даже те вещественные варианты, которые совпали после округления.
                key=(degree, ending, candidate_points.tobytes(), steps.tobytes())
                if key in seen:
                    return False
                seen.add(key)
                trajectory=_timed(task, candidate_points, d, degree, ending)
                # Ни один новый кандидат не отправляется в физику до штатной статической проверки.
                if trajectory is None or not checker.check(trajectory).ok:
                    return False
                attempts+=1
                result=rollout(task, trajectory, gui=False)
                if result.report.ok and result.lap_time is not None and result.lap_time<best_lap:
                    best, best_lap=trajectory, float(result.lap_time)
                    # Сохраняем только улучшения фактического времени, не планового времени.
                    history.append((best_lap,best))
                    if len(history)>5:
                        # Удаляем самый старый промежуточный успех, сохраняя первый запасной.
                        del history[1]
                    tuned_points=candidate_points.copy()
                    tuned_times=d.copy()
                    tuned_ending=ending
                    return True
                return False

            # SLSQP даёт быстрый план, затем несколько симуляций исправляют
            # ошибки отслеживания. Это оптимизация входной траектории, а не изменение контроллера.
            def learn(seed_points,seed_times,jerks):
                nonlocal best,best_lap,attempts,tuned_points,tuned_times,tuned_ending,degree
                from clover2gym.util.geometry import find_gate_crossings
                initial_attempts=attempts
                # Пробуем несколько ограничений рывка и начальных приближений.
                for profile,jerk in enumerate(jerks):
                    if time.perf_counter()>=deadline-0.3:
                        break
                    initial_points=seed_points.copy()
                    initial_times=seed_times.copy()
                    # Третье начальное приближение: немного сокращаем времена и
                    # смещаем точки внутрь поворотов, чтобы выйти в другую локальную область поиска.
                    if profile==2:
                        initial_times*=0.95
                        initial_times[0]*=0.85
                        for i,gate in enumerate(task.gates,1):
                            a=initial_points[i-1]-initial_points[i]
                            b=initial_points[i+1]-initial_points[i]
                            direction=a/max(np.linalg.norm(a),1e-9)+b/max(np.linalg.norm(b),1e-9)
                            direction-=np.dot(direction,gate.normal)*gate.normal
                            room=max(0.0,gate.opening_radius-task.constraints.gate_margin-0.18)
                            initial_points[i]+=0.3*room*direction/max(np.linalg.norm(direction),1e-9)
                    # Численный поиск всегда использует квинтический сплайн с нулевыми
                    # скоростью и ускорением на концах. На один вызов оставляем не больше 1,5 с.
                    candidate=_continuous(task, initial_points, initial_times, 5, False,
                        budget=min(1.5, deadline-time.perf_counter()-0.3), jerk=jerk)
                    if candidate is None:
                        continue
                    q,d=candidate
                    # После непрерывной оптимизации слегка растягиваем время перед дискретизацией.
                    d*=1.05
                    # Не больше шести попыток коррекции на одно начальное приближение.
                    for iteration in range(6):
                        if time.perf_counter()>=deadline:
                            break
                        trajectory=_timed(task, q, d, 5, False)
                        # Ни один новый кандидат не отправляется в физику до штатной статической проверки.
                        if trajectory is None or not checker.check(trajectory).ok:
                            # Если план не прошёл статику, ослабляем его увеличением длительностей на 2%.
                            d*=1.02
                            continue
                        attempts+=1
                        # Здесь сохраняем телеметрию: она нужна, чтобы оценить фактическую ошибку в воротах.
                        result=rollout(task, trajectory, keep_log=True)
                        successful=result.report.ok and result.lap_time is not None
                        if successful and result.lap_time<best_lap:
                            best,best_lap=trajectory,float(result.lap_time)
                            # Сохраняем только улучшения фактического времени, не планового времени.
                            history.append((best_lap,best))
                            if len(history)>5:
                                # Удаляем самый старый промежуточный успех, сохраняя первый запасной.
                                del history[1]
                            tuned_points=q.copy()
                            tuned_times=d.copy()
                            tuned_ending=False
                            degree=5
                        log=result.log
                        # Шаг отсчётов не превышает ни лимита задачи, ни 0,01 секунды.
                        dt=min(float(task.timing.dt_max), 0.01)
                        # Восстанавливаем реальные времена узлов после того же округления, что в _timed.
                        knots=np.r_[0,np.cumsum(np.maximum(2,np.rint(d/dt)))*dt]
                        if successful:
                            # После успешного полёта пробуем ускорить следующий вариант примерно на 1,5%.
                            d*=0.985
                        moved=False
                        for i,gate in enumerate(task.gates,1):
                            crossings=find_gate_crossings(gate,log['t'],log['pos'])
                            # Ищем фактическое пересечение около ожидаемого времени данного узла.
                            # Это помогает отличать повторные пересечения той же плоскости на петлях.
                            nearby=[c for c in crossings if abs(c.t-knots[i])<max(0.7,d[i-1])]
                            if nearby:
                                crossing=min(nearby,key=lambda c:abs(c.t-knots[i]))
                                # Ошибка в плоскости ворот: куда нужно сдвинуть фактическую точку прохода.
                                error=gate.center-crossing.point
                            # Если пересечения нет, но нужное время уже прошло, используем
                            # положение в этот момент и удаляем компонент ошибки вдоль нормали.
                            elif log['t'][-1]>knots[i]+0.1:
                                point=np.array([np.interp(knots[i],log['t'],log['pos'][:,j]) for j in range(3)])
                                error=gate.center-point
                                error-=np.dot(error,gate.normal)*gate.normal
                            else:
                                continue
                            # Применяем 70% коррекции, чтобы уменьшить риск слишком резкого изменения плана.
                            error*=0.7
                            # Одна коррекция ограничена 18 см.
                            error*=min(1,0.18/max(np.linalg.norm(error),1e-9))
                            moved=moved or np.linalg.norm(error)>1e-6
                            q[i]+=error
                            offset=q[i]-gate.center
                            # После коррекции точка остаётся во вписанном круге с запасом
                            # по условию и ещё 6 см. Полная статика всё равно обязательна.
                            radius=max(0.0,gate.opening_radius-task.constraints.gate_margin-0.06)
                            length=np.linalg.norm(offset)
                            if length>radius:
                                q[i]=gate.center+offset*radius/max(length,1e-9)
                        result.log.clear()
                        # Если данных для смещения нет, пробуем более медленный план вместо
                        # повторного запуска полностью одинаковой попытки.
                        if not moved:
                            d*=1.06
                return attempts-initial_attempts

            # Дополнительные полёты learn учитываются в последующих порогах,
            # чтобы не отнять у обычного уточнения его запланированное число попыток.
            extra_spent=0
            if not shoulders and len(points)==len(task.gates)+2:
                extra_spent+=learn(points.copy(),durations.copy(),(40,60,40))
            # Берём независимый снимок лучшей геометрии для серии пробных изменений.
            points=tuned_points.copy()
            durations=tuned_times.copy()
            # Первая серия улучшений: общий темп, время разгона и смещение точек в поворотах.
            variants=[]
            for scale in (0.99, 0.98, 0.96):
                variants.append((points, durations*scale))
            for start, scale in ((0.85, 0.99), (0.70, 0.99), (1.15, 0.96)):
                d=durations.copy()*scale
                d[0]*=start
                variants.append((points, d))
            if not shoulders and len(points)==len(task.gates)+2:
                for fraction in (0.15, 0.30):
                    shifted=points.copy()
                    for i, gate in enumerate(task.gates, 1):
                        a=points[i-1]-points[i]
                        b=points[i+1]-points[i]
                        direction=a/max(np.linalg.norm(a), 1e-9)+b/max(np.linalg.norm(b), 1e-9)
                        direction-=np.dot(direction, gate.normal)*gate.normal
                        direction/=max(np.linalg.norm(direction), 1e-9)
                        room=max(0.0, gate.opening_radius-task.constraints.gate_margin-0.12)
                        shifted[i]+=direction*room*fraction
                    for scale in (1.0, 0.97, 0.93):
                        variants.append((shifted, durations*scale))
            for candidate_points, d in variants:
                if refine(candidate_points, d, MAX_ROLLOUTS+REFINE_ROLLOUTS+extra_spent) is None:
                    break

            if not shoulders and len(tuned_points)==len(task.gates)+2:
                # Повторно запускаем совместную оптимизацию из уже улучшенного плана.
                # Другое начальное приближение может привести к лучшему локальному решению.
                extra_spent+=learn(tuned_points.copy(),tuned_times.copy(),(40,))

            limit=MAX_ROLLOUTS+REFINE_ROLLOUTS+EXTRA_ROLLOUTS+extra_spent
            p=tuned_points.copy()
            base=tuned_times.copy()
            # Даём больше времени после финиша и пробуем ускорить основную часть.
            # Торможение после ворот не должно без необходимости ограничивать время финиша.
            for tail in (1.3, 1.7):
                for scale in (0.97, 0.93, 0.88):
                    d=base*scale
                    d[-1]*=tail
                    if refine(p, d, limit) is None:
                        break

            p=tuned_points.copy()
            base=tuned_times.copy()
            # По углам между соседними хордами оцениваем сложность поворотов.
            chords=np.diff(p, axis=0)
            directions=chords/np.maximum(np.linalg.norm(chords, axis=1, keepdims=True), 1e-9)
            turns=np.zeros(len(p))
            turns[1:-1]=np.arccos(np.clip(np.sum(directions[:-1]*directions[1:], axis=1),-1, 1))
            # Сегмент считается сложным, если сложен хотя бы один из его концов.
            importance=np.maximum(turns[:-1], turns[1:])
            importance/=max(float(importance.max()), 1e-9)
            # Пробуем сильнее сжать временные интервалы на более прямых участках.
            for amount in (0.10, 0.20, 0.30):
                factors=1-amount*(1-importance)
                factors[-1]=1.0
                if refine(p, base*factors, limit) is None:
                    break

            p=tuned_points.copy()
            base=tuned_times.copy()
            for start, scale in ((0.85, 0.98), (0.70, 0.98), (1.2, 0.93)):
                d=base*scale
                d[0]*=start
                d[-1]=base[-1]
                if refine(p, d, limit) is None:
                    break

            p=tuned_points.copy()
            base=tuned_times.copy()
            for scale in (0.99, 0.97, 0.95):
                if refine(p, base*scale, limit) is None:
                    break

            # Локальная настройка самых длинных сегментов: отдельные интервалы
            # сокращаются на 8%, а при неудаче — на 3%.
            limit+=LOCAL_ROLLOUTS
            order=np.argsort(-tuned_times[:-1])[:12]
            for index in order:
                if attempts>=limit or time.perf_counter()>=deadline:
                    break
                for factor in (0.92, 0.97):
                    d=tuned_times.copy()
                    d[index]*=factor
                    result=refine(tuned_points, d, limit)
                    if result is None or result:
                        break

            # Следующая серия: свободная конечная скорость и отдельные смещения ворот.
            limit+=FINAL_ROLLOUTS
            p=tuned_points.copy()
            base=tuned_times.copy()
            for tail in (0.5, 0.7, 0.9):
                for scale in (0.98, 0.94):
                    d=base*scale
                    d[-1]*=tail
                    if refine(p, d, limit, True) is None:
                        break
            if not shoulders and len(tuned_points)==len(task.gates)+2:
                p=tuned_points
                a=p[:-2]-p[1:-1]
                b=p[2:]-p[1:-1]
                a/=np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-9)
                b/=np.maximum(np.linalg.norm(b, axis=1, keepdims=True), 1e-9)
                bend=np.linalg.norm(a+b, axis=1)
                # Сначала уточняем до десяти самых выраженных поворотов.
                order=np.argsort(-bend)[:10]
                for index in order:
                    if attempts>=limit or time.perf_counter()>=deadline:
                        break
                    i=int(index)+1
                    gate=task.gates[index]
                    p=tuned_points
                    a=p[i-1]-p[i]
                    b=p[i+1]-p[i]
                    direction=a/max(np.linalg.norm(a), 1e-9)+b/max(np.linalg.norm(b), 1e-9)
                    direction-=np.dot(direction, gate.normal)*gate.normal
                    direction/=max(np.linalg.norm(direction), 1e-9)
                    # Пробуем сдвиг на 10 см в обе стороны вдоль направления изгиба,
                    # затем ограничиваем получившееся смещение размером проёма.
                    for step in (0.10,-0.10):
                        q=tuned_points.copy()
                        q[i]+=step*direction
                        offset=q[i]-gate.center
                        radius=max(0.0, gate.opening_radius-task.constraints.gate_margin-0.06)
                        length=np.linalg.norm(offset)
                        if length>radius:
                            q[i]=gate.center+offset*radius/max(length, 1e-9)
                        result=refine(q, tuned_times*0.99, limit)
                        if result is None or result:
                            break

            for factor in (0.94, 0.985):
                order=np.argsort(-tuned_times[:-1])[:16]
                for index in order:
                    if attempts>=limit or time.perf_counter()>=deadline:
                        break
                    d=tuned_times.copy()
                    d[index]*=factor
                    if refine(tuned_points, d, limit) is None:
                        break

            p=tuned_points.copy()
            base=tuned_times.copy()
            for scale in (0.99, 0.98, 0.96):
                if refine(p, base*scale, limit) is None:
                    break

            # Ещё два прохода уменьшения интервалов. Прекращаем их, если
            # целый проход не улучшил фактическое время.
            limit+=32
            for factor in (0.97, 0.985):
                previous=best_lap
                order=np.argsort(-tuned_times[:-1])[:16]
                for index in order:
                    if attempts>=limit or time.perf_counter()>=deadline:
                        break
                    d=tuned_times.copy()
                    d[index]*=factor
                    if refine(tuned_points, d, limit) is None:
                        break
                if best_lap>=previous-1e-5:
                    break

            # Последнее уточнение работает целыми отсчётами, а не процентами.
            # Оно полезно, когда малое процентное изменение исчезает при округлении.
            limit+=48
            # Шаг отсчётов не превышает ни лимита задачи, ни 0,01 секунды.
            dt=min(float(task.timing.dt_max), 0.01)
            # Сначала пробуем убрать два отсчёта dt, затем один.
            for ticks in (2, 1):
                order=np.argsort(-tuned_times[:-1])[:24]
                for index in order:
                    if attempts>=limit or time.perf_counter()>=deadline:
                        break
                    d=np.maximum(2, np.rint(tuned_times/dt))*dt
                    d[index]-=ticks*dt
                    if d[index]<2*dt-1e-9:
                        continue
                    if refine(tuned_points, d, limit) is None:
                        break
    finally:
        if world is not None:
            try:
                if initial is not None:
                    # Освобождаем сохранённое состояние перед закрытием внутреннего мира.
                    pb.removeState(initial, physicsClientId=world.client)
            finally:
                world.close()
        # Восстанавливаем состояние журнала даже после исключения в поиске.
        logger.disabled=old_disabled

    # Явная ошибка, если ни одна попытка не дала успешного полёта.
    if best is None:
        raise RuntimeError(
            "No successful trajectory"
        )
    # Независимая контрольная стадия использует обычный rollout,
    # который создаёт и закрывает новый мир для каждой проверки.
    from clover2gym.sim.rollout import rollout as verify_flight
    # Перепроверяем до трёх последних рекордов, начиная с наиболее быстрого.
    for lap,trajectory in sorted(history[-3:],key=lambda item:item[0]):
        # После 51 секунды не начинаем следующую контрольную проверку.
        # Уже запущенная проверка не прерывается, поэтому это не жёсткий общий тайм-аут.
        if time.perf_counter()>started+51.0:
            break
        if verify_flight(task,trajectory,gui=False).report.ok:
            return trajectory
    # Если новые контрольные попытки не подтвердились или время вышло,
    # резервом служит первый успешный план внутреннего поиска. Повторный
    # успех этого резерва в новой сцене здесь не гарантируется.
    if history:
        return history[0][1]
    return best
