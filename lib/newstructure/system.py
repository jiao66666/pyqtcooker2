from lib.newstructure.eventbus import EventBus
from lib.newstructure.stepmotordriver import StepMotor
from lib.newstructure.spinmotordriver import SpinMotor
from lib.newstructure.feedmotordriver import FeederMotor
from lib.newstructure.potstate_machine import PotStateMachine
from lib.newstructure.icestate_machine import IceStateMachine
from lib.newstructure.scancycle import ScanCycle
from lib.newstructure.trackmanager import TrackManager
from lib.newstructure.constant import *
from lib.newstructure.potstepbuilder import PotStepBuilder
from lib.newstructure.icestepbuilder import IceStepBuilder
from lib.newstructure.basecom import RS485Communication
import threading

from lib.newstructure.logger import init_logger
log_writer = init_logger()

from lib.newstructure.runtime import runtime
from lib.newstructure.stepmotorpollingservice import StepMotorPollingService
from lib.newstructure.spinmotorpollingservice import SpinMotorPollingService
from lib.newstructure.feedermotorpollingservice import FeederMotorPollingService

from lib.newstructure.motioncontroller import MotionController
from lib.newstructure.stepmotor_manager import StepMotorManager
from lib.newstructure.feedermotor_manager import FeederMotorManager
from lib.newstructure.spinmotor_manager import SpinMotorManager
from lib.newstructure.heatermotor_manager import HeaterMotorManager
from lib.newstructure.heater3motor_manager import Heater3MotorManager
from lib.newstructure.heaterpollingservice import HeaterPollingService
from lib.newstructure.resourcemanager import ResourceManager


import lib.newstructure.tools as tools
from lib.newstructure.websocket_runtime import websocket_server
from lib.newstructure.mock import MockMotor
import time

from lib.newstructure.icestorage import IceStorage,IceStorage_SK
from lib.newstructure.thermal_sensor import ThermalSensor


#系统构建中心
def build_system():
    bus = EventBus()
    trackmanager = TrackManager()
    
    boards = buildboards()

    motors = buildmotors(bus,boards)
    resource_manager = ResourceManager(bus)

    motors_manager = build_motors_manager(bus,boards,motors)

    potstepbuilder = PotStepBuilder(motors)
    icestepbuilder = IceStepBuilder(motors)
    icestorage     = IceStorage()
    icestorage_sk  = IceStorage_SK()
    motion_controller = MotionController(boards["stepmotor"],MOTION_INTERVAL)
    thermal_sensor = ThermalSensor(
                        port=THERMAL_PORT,
                        on_data=lambda data: bus.publish("THERMAL_DATA", data)
                    )

    from lib.newstructure.cookservice import CookerService
    from lib.newstructure.iceservice import IceService

    pot1 = PotStateMachine(1, bus, trackmanager, motion_controller)
    pot2 = PotStateMachine(2, bus, trackmanager, motion_controller)
    ice = IceStateMachine(bus,resource_manager,icestorage,icestorage_sk)

    potmockmotor = MockMotor(BOARDTYPE_STEP,websocket_server,MOCK_INTERVAL)
    icemockmotor = MockMotor(BOARDTYPE_ICE,websocket_server,MOCK_INTERVAL)
    stepmotorpolling = StepMotorPollingService(boards["stepmotor"],bus,motors["stepmotor"],potmockmotor,websocket_server,STEP_POLLING_INTERVAL)
    spinmotorpolling = SpinMotorPollingService(boards["spinmotor"],bus,motors["spinmotor"],websocket_server,SPIN_POLLING_INTERVAL)
    feedermotorpolling = FeederMotorPollingService(boards["feedermotor"],bus,motors["feedermotor"],websocket_server,FEEDER_POLLING_INTERVAL)
    icemotorpolling = StepMotorPollingService(boards["icemotor"],bus,motors["icemotor"],icemockmotor,websocket_server,ICE_POLLING_INTERVAL)
    heaterpolling   = HeaterPollingService(boards["heater3motor"],websocket_server,HEATER_POLLING_INTERVAL)

  
    system = {
        "state": {
            "mode": "INIT",   # READY / EMERGENCY / RECOVERING / ERROR / UNCONNECTED
            "dirty": False     # 是否需要恢复重新初始化
        },

        "bus": bus,
        "trackmanager": trackmanager,
        "potstepbuilder": potstepbuilder,
        "icestepbuilder":icestepbuilder,
        "pots": {
            1: pot1,
            2: pot2
        },
        "ice":ice,
        "stepmotorpolling": stepmotorpolling,
        "spinmotorpolling":spinmotorpolling,
        "feedermotorpolling":feedermotorpolling,
        "icemotorpolling":icemotorpolling,
        "heaterpolling":heaterpolling,
        "motioncontroller":motion_controller,
        "boards":boards,
        "websocket":websocket_server,
        "motors":motors,
        "stepmotorsmanager":motors_manager["step"],
        "feedermotorsmanager":motors_manager["feeder"],
        "spinmotorsmanager":motors_manager["spin"],
        "icemotorsmanager":motors_manager["ice"],
        "heatermotorsmanager":motors_manager["heater"],
        "heater3motorsmanager":motors_manager["heater3"],
        "potmockmotor":potmockmotor,
        "icemockmotor":icemockmotor,
        "resource_manager":resource_manager,
        "icestorage": icestorage,
        "icestorage_sk":icestorage_sk,
        "thermal_sensor":thermal_sensor
    }

    cookservice = CookerService(system,resource_manager)
    system["cookservice"] = cookservice

    iceservice = IceService(system,resource_manager)
    system["iceservice"] = iceservice

    websocket_server.set_system(system)

    return system


def set_system_state(system, mode):
    system["state"]["mode"] = mode


def set_system_dirty(system, value: bool):
    system["state"]["dirty"] = value



def recovery_system(system):
    print("recovery system .....")
    system["state"]["dirty"]=False
    system["state"]["mode"]="READY"
    system["pots"][1].reset()
    system["pots"][2].reset()
    system["ice"].reset()
    system["resource_manager"].reset()
    system["icestorage"].reset()
    system["icestorage_sk"].reset()
    if "stepmotorpolling" in system:
        system["stepmotorpolling"].reset_mock()
    if "icemotorpolling"  in system:
        system["icemotorpolling"].reset_mock()    
    return True

def start_system_state(system):
    system["state"]["started"] = True
    system["state"]["start_time"] = time.time()


def stop_system_state(system):
    system["state"]["started"] = False
    system["state"]["start_time"] = None


def shutdown_device(system):
    system["stepmotorsmanager"].stop_all_motors()
    system["icemotorsmanager"].stop_all_motors()
    system["spinmotorsmanager"].stop_all_motors()
    system["feedermotorsmanager"].stop_all_motors()
    system["heater3motorsmanager"].switch("off")

    system["pots"][1].reset()
    system["pots"][2].reset()
    system["ice"].reset()
    system["state"]["mode"] = "OFF"
    system["state"]["dirty"] = True
    system["potmockmotor"].stop()
    system["icemockmotor"].stop()
    runtime.clear_all_executions()
    return True



_system_shutdown = False

def shutdown_system(system):
    global _system_shutdown

    if _system_shutdown:
        print("系统已经关闭，跳过重复关闭")
        return True

    _system_shutdown = True

    print("系统关闭中...")
    # A. 关闭模拟数据
    system["potmockmotor"].stop()
    system["icemockmotor"].stop()

    # =========================
    # 0. 先安全停止所有电机（新增）
    # =========================
    try:
        if "stepmotorsmanager" in system:
            print("停止所有电机...")
            system["stepmotorsmanager"].stop_all_motors()
            system["stepmotorsmanager"].reset_home_all()
        if "icemotorsmanager" in system:    
            system["icemotorsmanager"].stop_all_motors()
            system["icemotorsmanager"].reset_home_all()
        if "spinmotorsmanager" in system:
            system["spinmotorsmanager"].stop_all_motors()
        if "feedermotorsmanager" in system:   
            system["feedermotorsmanager"].stop_all_motors()
        if "heater3motorsmanager" in system:
            system["heater3motorsmanager"].switch("off")    
    except Exception as e:
        print(f"停止电机失败: {e}")

    # =========================
    # 1. 清理系统运行状态（新增重点）
    # =========================
    try:
        if runtime:
            print("清理runtime状态...")
            runtime.clear_pot(POT1)  
            runtime.clear_pot(POT2)  
    except Exception as e:
        print(f"runtime清理失败: {e}")

    # 2. 停止循环类组件
    if "stepmotorpolling" in system:
        system["stepmotorpolling"].stop()

    if "spinmotorpolling" in system:
        system["spinmotorpolling"].stop()   

    if "feedermotorpolling" in system:
        system["feedermotorpolling"].stop()      

    if "icemotorpolling"  in system:
        system["icemotorpolling"].stop()  

    if "heaterpolling" in system:
        system["heaterpolling"].stop()        

    if "scancycle" in system:
        system["scancycle"].stop()

    if "motioncontroller" in system:
        system["motioncontroller"].stop()  

    if "websocket" in system:
        system["websocket"].stop()     

    if "thermal_sensor" in system:
        system["thermal_sensor"].stop()  
        system["thermal_sensor"].stop_simulation()
           

    # 3. 关闭所有 RS485 连接
    boards = system.get("boards", {})
    for name, board in boards.items():
        try:
            if hasattr(board, "disconnect"):
                print(f"关闭串口: {name}")
                board.disconnect()
        except Exception as e:
            print(f"关闭 {name} 失败: {e}")

    # =========================
    # 4. 最终系统状态标记（新增）
    # =========================
    try:
        system["state"]["mode"]  = "OFF"
        system["state"]["dirty"] = False
    except Exception as e:
        print(f"系统状态设置失败: {e}")


    runtime.clear_all_executions()
    print("系统关闭完成")

    return True

#RS485连接创建
def buildboards():
    boards = {}
    boardlist = tools.get_boardlist()
    for item in boardlist:
        conn = RS485Communication(
            port=item["port"],
            baudrate=item["baudrate"],
            timeout=item["timeout"],
            board_id=item["board_id"]
        )
        conn.connect()
        boards[item["name"]] = conn
    return boards

#rs485连接


#电机创建
def buildmotors(bus,boards):
    return {
        "stepmotor":{
            POT_BACKUP_MOTOR: StepMotor("pot_backup_motor", 0, bus, boards["stepmotor"]),
            POT1_FLIP_MOTOR: StepMotor("pot1_flip_motor", 1, bus, boards["stepmotor"]),
            POT1_MOVE_MOTOR: StepMotor("pot1_move_motor", 2, bus, boards["stepmotor"]),
            POT2_FLIP_MOTOR: StepMotor("pot2_flip_motor", 3, bus, boards["stepmotor"]),
            POT2_MOVE_MOTOR: StepMotor("pot2_move_motor", 4, bus, boards["stepmotor"])
        },
        "feedermotor":{
            POT1_FLAVORMOTOR1: FeederMotor("pot1_flavor_motor1", 1, bus, boards["feedermotor"]),
            POT1_FLAVORMOTOR2: FeederMotor("pot1_flavor_motor2", 2, bus, boards["feedermotor"]),
            POT1_FLAVORMOTOR3: FeederMotor("pot1_flavor_motor3", 3, bus, boards["feedermotor"]),
            POT1_FLAVORMOTOR4: FeederMotor("pot1_flavor_motor4", 4, bus, boards["feedermotor"]),
            POT1_FLAVORMOTOR5: FeederMotor("pot1_flavor_motor5", 5, bus, boards["feedermotor"]),
            POT1_FLAVORMOTOR6: FeederMotor("pot1_flavor_motor6", 6, bus, boards["feedermotor"]),
            POT1_FLAVORMOTOR7: FeederMotor("pot1_flavor_motor7", 7, bus, boards["feedermotor"]),
            POT1_FLAVORMOTOR8: FeederMotor("pot1_flavor_motor8", 8, bus, boards["feedermotor"]),
            POT2_FLAVORMOTOR9: FeederMotor("pot2_flavor_motor9", 9, bus, boards["feedermotor"]),
            POT2_FLAVORMOTOR10: FeederMotor("pot2_flavor_motor10", 10, bus, boards["feedermotor"]),
            POT2_FLAVORMOTOR11: FeederMotor("pot2_flavor_motor11", 11, bus, boards["feedermotor"]),
            POT2_FLAVORMOTOR12: FeederMotor("pot2_flavor_motor12", 12, bus, boards["feedermotor"]),
            POT2_FLAVORMOTOR13: FeederMotor("pot2_flavor_motor13", 13, bus, boards["feedermotor"]),
            POT2_FLAVORMOTOR14: FeederMotor("pot2_flavor_motor14", 14, bus, boards["feedermotor"]),
            POT2_FLAVORMOTOR15: FeederMotor("pot2_flavor_motor15", 15, bus, boards["feedermotor"]),
            POT2_FLAVORMOTOR16: FeederMotor("pot2_flavor_motor16", 16, bus, boards["feedermotor"])
        },
        "spinmotor":{
            POT1_SPIN_MOTOR:SpinMotor("pot1_spin_motor", 0, bus, boards["spinmotor"]),
            POT2_SPIN_MOTOR:SpinMotor("pot2_spin_motor", 1, bus, boards["spinmotor"])
        },
        "icemotor":{
            ICE_MOTOR_X: StepMotor("ice_motor_x", 0, bus, boards["icemotor"]),
            ICE_MOTOR_DOOR: StepMotor("ice_motor_door", 1, bus, boards["icemotor"]),
            ICE_MOTOR_Y: StepMotor("ice_motor_y", 2, bus, boards["icemotor"]),
            ICE_MOTOR_Z: StepMotor("ice_motor_z", 3, bus, boards["icemotor"]),
            ICE_MOTOR_SPIN: StepMotor("ice_motor_spin", 4, bus, boards["icemotor"])
        }
    }

#电机管理器创建
def build_motors_manager(bus,boards,motors):
    return {
        "step":StepMotorManager(boards["stepmotor"].board_id,motors["stepmotor"],boards["stepmotor"]),
        "feeder":FeederMotorManager(boards["feedermotor"].board_id,motors["feedermotor"],boards["feedermotor"]),
        "spin":SpinMotorManager(boards["spinmotor"].board_id,motors["spinmotor"],boards["spinmotor"]),
        "ice":StepMotorManager(boards["icemotor"].board_id,motors["icemotor"],boards["icemotor"]),
        "heater":HeaterMotorManager(boards["heatermotor"].board_id,{},boards["heatermotor"]),
        "heater3":Heater3MotorManager(boards["heater3motor"].board_id,{},boards["heater3motor"]),
        }

#初始化轮询状态
def init_system():
    for motor_id in POT_MOTOR_LIST:
        runtime.init_motor(BOARDTYPE_STEP,motor_id,"step_pot")
    for motor_id in SPIN_MOTOR_LIST:
        runtime.init_motor(BOARDTYPE_SPIN,motor_id,"spin_pot")
    for motor_id in FEED_MOTOR_LIST:
        runtime.init_motor(BOARDTYPE_FEEDER,motor_id,"feeder_pot")
    for motor_id in ICE_MOTOR_LIST:
        runtime.init_motor(BOARDTYPE_ICE,motor_id,"step_ice")            



def start_thermal_sensor(system):
    def _start():
        try:
            system["thermal_sensor"].start()
            print("温度传感器启动成功")
        except Exception as e:
            print(f"温度传感器启动失败: {e}")

    thread = threading.Thread(
        target=_start,
        name="ThermalSensorStart",
        daemon=True
    )
    thread.start()

    return thread


#启动主TICK循环
def run_system(system):
    start_scan_cycle(system)
    system["motioncontroller"].start()
    system["websocket"].start()
    system["thermal_sensor"].start_simulation()


def start_scan_cycle(system):

    scan_devices = []
    # 每次调用都重新检测步进板
    if system["stepmotorpolling"].is_active():
        system["stepmotorpolling"].start()
        scan_devices.extend([
            system["pots"][1],
            system["pots"][2]
        ])
        print("步进板已联通")
    # 每次调用都重新检测冰柜板
    if system["icemotorpolling"].is_active():
        system["icemotorpolling"].start()
        scan_devices.append(system["ice"])
        print("冰柜板已联通")

    # 每次调用都重新检测加热板
    if system["heaterpolling"].is_active():
        system["heaterpolling"].start()

    # 更新系统状态
    if not scan_devices:
        system["state"]["mode"] = "UNCONNECTED"
        print("没有可用控制板，机器未准备就绪")
        return False

    system["state"]["mode"] = "INIT"
    # 已经启动则不重复创建
    if "scancycle" in system:
        if system["scancycle"].is_running():
            print("ScanCycle 已经运行")
            return True
        
    system["scancycle"] = ScanCycle(
        scan_devices,
        STATEMACHINE_INTERVAL
    )
    system["scancycle"].start()
    print("ScanCycle 启动成功")
    return True



_system = None
_system_lock = threading.Lock()

#获取系统实例
def get_system():
    global _system

    if _system is None:
        with _system_lock:
            if _system is None:   # 双重检查锁（防并发）
                _system = build_system()

    return _system
