import crcmod
from lib.newstructure.constant import *
from lib.newstructure.runtime import runtime
from lib.newstructure.websocket_runtime import websocket_server

import sys
import random
import time
import re

class CRCUtil:
    crc16_func = crcmod.mkCrcFun(
        0x18005,
        rev=True,
        initCrc=0xFFFF,
        xorOut=0x0000
    )

    @staticmethod
    def crc16(data: str) -> str:
        return f"{CRCUtil.crc16_func(data.encode('utf-8')):04X}"

    @staticmethod
    def lrc(data: str) -> str:
        total = 0

        start_idx = data.find('#')
        end_idx = data.find('*')

        if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
            for char in data[start_idx:end_idx + 1]:
                total += ord(char)

        checksum = total % 256
        return f"{checksum:02X}"
    

def parse_motor_status(status_str: str):
    """从电机状态字符串中提取状态信息"""
    # 按 * 分隔字符串
    parts = status_str.split('*')
    if len(parts) > 1:
        return parts[1]  # 返回第二个元素
    else:
        return None  # 如果没有 *，返回 None

def parse_motor_pulses(response: str):
    """从电机状态字符串中提取状态信息"""
    # 按 * 分隔字符串
    if response.count('*') == 2:
        # 提取两个 * 之间的部分作为参数
        start_index = response.index('*') + 1  # 第一个 * 后的开始位置
        end_index = response.rindex('*')  # 最后一个 * 的位置
        content = response[start_index:end_index]  # 获取 * 之间的内容

        return content
    else:
        return None   


def parse_all_motor_status(response: str):
    """
    解析所有电机状态响应。

    示例：
        #ALLRunStatus,2,0*11111*B8

    返回：
        "11111"

    其中每一位对应一个电机：
        0 -> STOPING
        1 -> PAUSEING
        2 -> ORGING
        3 -> RUNING
        4 -> ERROR
    """

    parts = response.split('*')

    # 正常格式：
    # [协议内容, 状态数据, CRC]
    if len(parts) != 3:
        return None

    status = parts[1].strip()

    # ALLRunStatus 应该返回5路电机状态
    if len(status) != 5:
        return None

    # 每一位都应该是 0~4
    if not all(char in "01234" for char in status):
        return None

    return status


def parse_all_motor_pulses(response: str):
    """
    解析所有电机脉冲数响应。

    示例：
        #ALLPulse,2,0*-1,-122163,-40762,+141152,+111803*5F

    返回：
        "-1,-122163,-40762,+141152,+111803"
    """

    parts = response.split('*')

    # 正常格式：
    # [协议内容, 脉冲数据, CRC]
    if len(parts) != 3:
        return None

    pulse_data = parts[1].strip()

    if not pulse_data:
        return None

    items = pulse_data.split(',')

    # ALLPulse 应该返回5路电机脉冲
    if len(items) != 5:
        return None

    # 验证每个数据确实是整数
    try:
        for item in items:
            int(item.strip())
    except ValueError:
        return None

    return pulse_data


def get_codiment_speed(motor_id):
    for config in CODIMENTS_MAP.values():
        if config['motor_id'] == motor_id:
            return config['speed']

    return None


def circles_to_pulses(circles, step_angle = 1.8, microsteps = MICRO_STEP):
    # 每圈的步数 = 360 / 步距角
    steps_per_revolution = 360 / step_angle
    # 每圈的脉冲数 = 步数 * 细分数
    pulses_per_revolution = steps_per_revolution * microsteps
    # 总脉冲数 = 圈数 * 每圈的脉冲数
    total_pulses = int(circles * pulses_per_revolution)
    return total_pulses     


def pulses_to_circles(
        pulses,
        step_angle=1.8,
        microsteps=MICRO_STEP
):
    """
    脉冲转换为旋转圈数

    pulses:
        电机脉冲数，可正可负

    step_angle:
        步进电机步距角，默认1.8度

    microsteps:
        细分数

    return:
        电机旋转圈数，可正可负
    """

    # 每圈基础步数
    steps_per_revolution = 360 / step_angle

    # 每圈脉冲数
    pulses_per_revolution = (
        steps_per_revolution * microsteps
    )

    circles = pulses / pulses_per_revolution

    return round(circles,2)



def apply_action_params_override(template_name, action_params):
    """
    根据动作模板，动态覆盖指定动作的参数。

    参数:
        template_name : 动作模板名称
        action_params : 动作名称与覆盖参数的映射
    """

    template = ACTION_PARAMS_KEYLIST[template_name]

    stack = [template]

    while stack:
        current_template = stack.pop()

        for item in current_template:

            # 并行动作组
            if item[0] == "parallel":
                if len(item) > 1 and isinstance(item[1], list):
                    stack.append(item[1])
                continue

            # 普通动作
            action_name = item[1]

            override_data = action_params.get(action_name)

            if override_data:
                runtime.set_action_override(
                    action_name,
                    override_data
                )

            # 子动作树（备选动作）
            if len(item) > 3 and item[3]:
                stack.append(item[3])


# 按电机类型批量覆盖参数
def apply_action_params_override_bymotortype(template_name, motor_params):
    template = ACTION_PARAMS_KEYLIST[template_name]
    stack = [template]

    while stack:
        current_template = stack.pop()

        for item in current_template:
            motor_type = item[0]
            action_name = item[1]
            override_data = motor_params.get(motor_type)

            if override_data:
                runtime.set_motor_type_action_override(
                    motor_type, action_name, override_data
                )

            if len(item) > 3 and item[3]:
                stack.append(item[3])


def get_pot_pos(potnum,postype):
    if potnum == 1:
        if postype == 'pos_outfood':
            print("移动到外倒料口1")
            flip_pos = POT1_POS_OUTFOOD_FLIP
            level_pos = POT1_POS_OUTFOOD_LEVEL
            msg = "移动到外倒料口1"
        elif postype == 'pos_infood':
            print("移动到内倒料口1")
            flip_pos = POT1_POS_INFOOD_FLIP
            level_pos = POT1_POS_INFOOD_LEVEL
            msg = "移动到内倒料口1"
        elif postype == 'pos_washpot':
            print("移动到洗锅位置1")
            flip_pos = POT1_POS_WASHPOT_FLIP
            level_pos = POT1_POS_WASHPOT_LEVEL
            msg = "移动到洗锅位置1"
        elif postype == 'pos_firepot':
            flip_pos = POT1_POS_FIREPOT_FLIP
            level_pos = POT1_POS_FIREPOT_LEVEL
            print("移动到灶位1") 
            msg = "移动到灶位1"
        else:
            print("未知位置")
            flip_pos = 0
            level_pos = 0
    else:
        if postype == 'pos_outfood':
            print("移动到外倒料口2")
            flip_pos = POT2_POS_OUTFOOD_FLIP
            level_pos = POT2_POS_OUTFOOD_LEVEL
            msg = "移动到外倒料口2"
        elif postype == 'pos_infood':
            print("移动到内倒料口2")
            flip_pos = POT2_POS_INFOOD_FLIP
            level_pos = POT2_POS_INFOOD_LEVEL
            msg = "移动到内倒料口2"
        elif postype == 'pos_washpot':
            print("移动到洗锅位置2")
            flip_pos = POT2_POS_WASHPOT_FLIP
            level_pos = POT2_POS_WASHPOT_LEVEL
            msg = "移动到洗锅位置2"
        elif postype == 'pos_firepot':
            flip_pos = POT2_POS_FIREPOT_FLIP
            level_pos = POT2_POS_FIREPOT_LEVEL
            print("移动到灶位2")        
            msg = "移动到灶位2"
        else:
            print("未知位置")
            flip_pos = 0
            level_pos = 0
            msg = "未知位置"
        
    return {"flip_pos":flip_pos,"level_pos":level_pos,"msg":msg}

def is_dev_mode():
    """判断是否是测试环境"""
    return not getattr(sys, 'frozen', False)    


def get_boardlist():
    if is_dev_mode():
        return [
            {
                "name":"stepmotor",
                "port":DEV_STEP_PORT,
                "baudrate":STEP_BAUT_RATE,
                "timeout":BOARD_TIMEOUT,
                "board_id":BOARDTYPE_STEP
            },
            {
                "name":"feedermotor",
                "port":DEV_FEED_PORT,
                "baudrate":FEED_BAUT_RATE,
                "timeout":BOARD_TIMEOUT,
                "board_id":BOARDTYPE_FEEDER
            },
            {
                "name":"spinmotor",
                "port":DEV_SPIN_PORT,
                "baudrate":STEP_BAUT_RATE,
                "timeout":BOARD_TIMEOUT,
                "board_id":BOARDTYPE_SPIN
            },
            {
                "name":"icemotor",
                "port":DEV_ICE_PORT,
                "baudrate":STEP_BAUT_RATE,
                "timeout":BOARD_TIMEOUT,
                "board_id":BOARDTYPE_ICE
            },
            {
                "name":"icedc",
                "port":DEV_ICEDC_PORT,
                "baudrate":ICEDC_BAUT_RATE,
                "timeout":BOARD_TIMEOUT,
                "board_id":BOARDTYPE_ICE_DC
            },
            {
                "name":"heatermotor",
                "port":DEV_HEATER_PORT,
                "baudrate":HEATER_BAUT_RATE,
                "timeout":BOARD_TIMEOUT,
                "board_id":BOARDTYPE_HEAT
            }
        ]
    else:
        return [
            {
                "name":"stepmotor",
                "port":STEP_PORT,
                "baudrate":STEP_BAUT_RATE,
                "timeout":BOARD_TIMEOUT,
                "board_id":BOARDTYPE_STEP
            },
            {
                "name":"feedermotor",
                "port":FEED_PORT,
                "baudrate":FEED_BAUT_RATE,
                "timeout":BOARD_TIMEOUT,
                "board_id":BOARDTYPE_FEEDER
            },
            {
                "name":"spinmotor",
                "port":SPIN_PORT,
                "baudrate":STEP_BAUT_RATE,
                "timeout":BOARD_TIMEOUT,
                "board_id":BOARDTYPE_SPIN
            },
            {
                "name":"icemotor",
                "port":ICE_PORT,
                "baudrate":STEP_BAUT_RATE,
                "timeout":BOARD_TIMEOUT,
                "board_id":BOARDTYPE_ICE
            },
            {
                "name":"icedc",
                "port":ICEDC_PORT,
                "baudrate":ICEDC_BAUT_RATE,
                "timeout":BOARD_TIMEOUT,
                "board_id":BOARDTYPE_ICE_DC
            },
            {
                "name":"heatermotor",
                "port":HEATER_PORT,
                "baudrate":HEATER_BAUT_RATE,
                "timeout":BOARD_TIMEOUT,
                "board_id":BOARDTYPE_HEAT
            }
        ]

#不在前端显示的命令（频率太高，没有必要）    
BLACK_CMDS_LIST = {
    "#ALLRUNSTATUS",#步进电机轮询
    "#ALLPULSE",    #步进电机轮询
    "#RUNSTATUS",   #旋转电机轮询
    "YT+GETFB=1"    #加料电机轮询
}


RECV_BLOCK_LIST = {
    "ALLRunStatus",
    "GETALLFB",
    "GETFB",
    "RunStatus",
    "ALLPulse"
}
# 两个锅各自维护自己的当前位置
current_positions = {

    1: {
        "x": 0,
        "y": 0
    },

    2: {
        "x": 0,
        "y": 0
    }

}


def trace_send(info):

       # 新锁控板二进制指令：只打印，不进入旧协议解析
    if isinstance(info, (bytes, bytearray)):
        print(f"[RS485二进制数据] {bytes(info).hex(' ').upper()}")
        data = []
        data.append({
            "type": "command",
            "info": bytes(info).hex(' ').upper(),
            "potid":0
        })
        websocket_server.send(data)
        return

    parts = info.split(",")
    cmd = parts[0].upper()
    board_id= int(parts[1])

    print(f"trace cmd is:{cmd}")
    if cmd in BLACK_CMDS_LIST:
        return

    if cmd == "#RUN" and board_id == BOARDTYPE_STEP:
        pulses = int(parts[3])
        motorid = int(parts[2])
        # 当前属于哪个锅
        potid = get_pot_id(motorid,BOARDTYPE_STEP)
    elif cmd == "#RUN" and board_id == BOARDTYPE_SPIN:
        motorid = int(parts[2])
        potid = get_pot_id(motorid,BOARDTYPE_SPIN)
    else:
        motorid = 0
        potid = 0    

    extra = translate_step_command(info,board_id)
    data = []
    data.append({
        "type": "command",
        "info": f"{info}({extra})",
        "potid":potid
    })

    websocket_server.send(data)

    if cmd == "#RUN" and board_id == BOARDTYPE_STEP:

        cordinfo = []

        # 当前锅的位置
        pos = current_positions[potid]

        # 本次移动量
        delta = pulses_to_circles(pulses)

        # -----------------------------
        # Y轴（翻锅）
        # -----------------------------
        if motorid in [
            POT1_FLIP_MOTOR,
            POT2_FLIP_MOTOR
        ]:

            if motorid == POT2_FLIP_MOTOR:
                pos["y"] -= delta
            else:
                pos["y"] += delta

        # -----------------------------
        # X轴（移动）
        # -----------------------------
        elif motorid in [
            POT1_MOVE_MOTOR,
            POT2_MOVE_MOTOR
        ]:

            # 目前两个锅方向一致
            pos["x"] -= delta

        # 发送当前锅轨迹
        corddata = {

            "type": "trajectory",

            "potid": potid,

            "x": round(pos["x"], 2),

            "y": round(pos["y"], 2)

        }

        cordinfo.append(corddata)

        print(
            "发送轨迹:",
            cordinfo
        )

        websocket_server.send(cordinfo)

    # print("ws:executing info", data)



def trace_recv(command,info,is_binary = False):
    if command in RECV_BLOCK_LIST:
        #print("跳过命令接受返回到前台")
        return
    #print("返回的消息到前台:",info)

    description = _translate_heater_response(command, info)
 
    if is_binary:
        rt_data = info.hex(' ').upper()
        if description:
            rt_data += f" ({description})"
    else:
        rt_data = info      

    data = []
    data.append({
        "type": "recv_info",
        "info": rt_data
    })
    websocket_server.send(data)




def _translate_heater_response(command, info):
    """翻译 HeaterProtocol 四种读取指令的返回数据"""
    if command not in ("READ_POWER", "READ_CURRENT", "READ_TEMP", "READ_ERROR","READ_FREQUENCY","READ_OUTPUT_CURRENT"):
        return None

    try:
        # info 是原始字节数据
        if not isinstance(info, bytes) or len(info) < 5:
            return "返回数据格式异常"

        # Modbus RTU 响应格式：
        # [板号][功能码][数据字节数][数据...][CRC低][CRC高]
        if info[1] & 0x80:
            return f"设备返回异常，异常码：0x{info[2]:02X}"

        if info[1] != 0x03:
            return f"功能码异常：0x{info[1]:02X}"

        byte_count = info[2]
        if byte_count < 2 or len(info) < 3 + byte_count + 2:
            return "寄存器数据长度异常"

        value = int.from_bytes(info[3:5], byteorder="big")

        if command == "READ_POWER":
            return f"当前功率：{value}%"

        elif command == "READ_CURRENT":
            return f"输入电流：{value / 100:.2f} A"

        elif command == "READ_TEMP":
            return f"机内温度：{value} ℃"

        elif command == "READ_ERROR":
            return _translate_heater_error(value)

        elif command == "READ_FREQUENCY":
            return f"当前工作频率：{value / 100:.2f} KHz"

        elif command == "READ_OUTPUT_CURRENT":
            return f"输出电流：{value} A"
        

    except Exception as e:
        return f"数据翻译失败：{e}"

    return None


def _translate_heater_error(value):
    """翻译 Heater 控制器故障代码"""

    error_map = {
        1: {
            "code": "E-01",
            "description": "没电流",
            "reason": "没接线圈、线圈断开，或者线圈电感量过大",
            "solution": "检查线圈连接；如果线圈电感量过大，可调节 F-11 减小试试"
        },
        2: {
            "code": "E-02",
            "description": "瞬间过流",
            "reason": "线圈短路、瞬间电流过大",
            "solution": "检查线圈是否短路"
        },
        3: {
            "code": "E-03",
            "description": "IGBT 温度传感器开路",
            "reason": "IGBT 传感器断开或没插好",
            "solution": "检查 IGBT 温度传感器及其接线"
        },
        4: {
            "code": "E-04",
            "description": "IGBT 过温保护",
            "reason": "散热器温度过高、风扇不转或堵塞",
            "solution": "检查散热器温度、风扇运行情况及风道是否堵塞"
        },
        5: {
            "code": "E-05",
            "description": "检测负载温度传感器故障",
            "reason": "指定功能才有",
            "solution": "检查负载温度传感器"
        },
        6: {
            "code": "E-06",
            "description": "检测负载温度传感器故障",
            "reason": "指定功能才有",
            "solution": "检查负载温度传感器"
        },
        7: {
            "code": "E-07",
            "description": "线圈电流过大",
            "reason": "输入或输出电流过大保护",
            "solution": "检查输入电流、输出电流及线圈负载"
        },
        8: {
            "code": "E-08",
            "description": "工作频率过高",
            "reason": "线圈电感量过小",
            "solution": "检查线圈电感量"
        }
    }

    # 支持直接传入 EnD
    if str(value).strip().upper() == "END":
        return (
            "故障代码：EnD；"
            "描述：定时工作日期结束；"
            "处理：需在 F-17 功能输入密码方可解除"
        )

    try:
        value = int(value)
    except (ValueError, TypeError):
        return f"未知故障代码：{value}"

    error = error_map.get(value)

    if not error:
        return f"未知故障代码：{value}"

    return (
        f"故障代码：{error['code']}；"
        f"描述：{error['description']}；"
        f"原因：{error['reason']}；"
        f"排查：{error['solution']}"
    )




def get_pot_id(motorid,board_id = BOARDTYPE_STEP):
    print(f"get motorid is:{motorid},ready to transform")
    if board_id == BOARDTYPE_STEP:
        if motorid in [POT1_MOVE_MOTOR,POT1_FLIP_MOTOR]:
            return POT1
        else:
            return POT2    
    elif board_id == BOARDTYPE_SPIN:
        if motorid in [POT1_SPIN_MOTOR]:
            return POT1
        else:
            return POT2  
    elif board_id == BOARDTYPE_FEEDER:
        if motorid in POT1_FLAVOR_LIST:
            return POT1
        else:
            return POT2       
    else:
        return 0       

def build_dc_action(command, direction, dc_speed, dc_time):
    if command == "longrun":
        return "spin_longrun", {
            "direction": direction,
            "speed": dc_speed
        }

    if command == "run":
        return "spin_run", {
            "direction": direction,
            "time": dc_time,
            "speed": dc_speed
        }
    if command == "speed":
        return "spin_speed", {
            "speed": dc_speed
        }

    if command == "speedall":
        return "spin_speedall", {
            "speed": dc_speed
        }
    
    return "spin_stop", {}   


def getTestDCMsg(pot,action,direction):
    
    if action == "spin_longrun":
        astr="长转"
    elif action == "spin_run":
        astr="正常转"
    elif action == "spin_stop":
        astr="停止"  
    elif action == "spin_speed":
        astr="速度"  
    elif action == "spin_speedall":
        astr="批量速度"
        pot="1-2"
    else:
        astr="执行"

    if direction > 0:
        dstr="正向"
    else:
        dstr="负向"

    return f"{pot}号锅{dstr} {astr}"        
            









def validate_board_command(boardtype: str, command: str) -> bool:
    """
    判断主板命令是否符合对应主板的命令格式。

    参数:
        boardtype: 主板类型
            - stepmotor
            - feedermotor

        command: 实际准备发送的命令字符串

    返回:
        True  -> 命令格式合法
        False -> 命令格式不合法
    """

    if not isinstance(boardtype, str):
        return False

    if not isinstance(command, str):
        return False

    boardtype = boardtype.strip().lower()
    command = command.strip()

    if not command:
        return False

    if boardtype == "stepmotor":
        return _validate_stepmotor_command(command)

    elif boardtype == "feedermotor" or boardtype == "spinmotor":
        return _validate_feedermotor_command(command)

    return False


# ============================================================
# StepMotor
# ============================================================

def _validate_stepmotor_command(command: str) -> bool:
    """
    stepmotor ASCII 协议命令格式检查。

    例如：

        #RUN,1,0,2560000,360*49
        #ALLRUN,1,0,32000,1080,32000,1080,-32000,1080,0,0,32000,1080*11
        #ENABLE,1,2*AF
        #SETBaudRate,115200*3C
    """

    # --------------------------------------------------------
    # 基础格式：
    #
    # #COMMAND,...*CHECKSUM
    #
    # StepMotor 校验码为 2 位十六进制
    # --------------------------------------------------------

    match = re.fullmatch(
        r"#([A-Za-z_]+)(?:,([^*]*))?\*([0-9A-Fa-f]{2})",
        command
    )

    if not match:
        return False

    cmd_name = match.group(1)
    param_string = match.group(2)
    checksum = match.group(3)

    params = []

    if param_string is not None:
        params = param_string.split(",")

    # ========================================================
    # 1. RUN
    #
    # #RUN,1,0,2560000,360*49
    #
    # 地址, 电机号, 脉冲数, 速度
    # ========================================================

    if cmd_name == "RUN":
        if len(params) != 4:
            return False

        address, motor, pulse, speed = params

        return (
            _is_uint(address) and
            _is_motor_id(motor) and
            _is_int(pulse) and
            _is_uint(speed)
        )

    # ========================================================
    # 2. ALLRUN
    #
    # #ALLRUN,1,0,
    #   pulse,speed,
    #   pulse,speed,
    #   pulse,speed,
    #   pulse,speed,
    #   pulse,speed
    # ========================================================

    elif cmd_name == "ALLRUN":
        if len(params) != 12:
            return False

        address = params[0]
        reserved = params[1]

        if not _is_uint(address):
            return False

        if not _is_uint(reserved):
            return False

        # 5 个电机，每个 pulse + speed
        for i in range(2, 12, 2):

            pulse = params[i]
            speed = params[i + 1]

            if not _is_int(pulse):
                return False

            if not _is_uint(speed):
                return False

        return True

    # ========================================================
    # 3. LONG
    #
    # #LONG,1,0,-1,360*85
    # ========================================================

    elif cmd_name == "LONG":
        if len(params) != 4:
            return False

        address, motor, value, speed = params

        return (
            _is_uint(address) and
            _is_motor_id(motor) and
            _is_int(value) and
            _is_uint(speed)
        )

    # ========================================================
    # 4. ORGRST
    #
    # #ORGRST,1,1,-2560000,100,720*20
    # ========================================================

    elif cmd_name == "ORGRST":
        if len(params) != 5:
            return False

        address, motor, pulse, limit_pulse, speed = params

        return (
            _is_uint(address) and
            _is_motor_id(motor) and
            _is_int(pulse) and
            _is_uint(limit_pulse) and
            _is_uint(speed)
        )

    # ========================================================
    # 5. ALLORGRST
    #
    # 地址,任意值,
    # pulse,xxx,speed × 5
    # ========================================================

    elif cmd_name == "ALLORGRST":

        if len(params) != 17:
            return False

        address = params[0]
        reserved = params[1]

        if not _is_uint(address):
            return False

        if not _is_uint(reserved):
            return False

        # 5 个电机
        for i in range(2, 17, 3):

            pulse = params[i]
            reserved_value = params[i + 1]
            speed = params[i + 2]

            if not _is_int(pulse):
                return False

            if not _is_uint(reserved_value):
                return False

            if not _is_uint(speed):
                return False

        return True

    # ========================================================
    # 6. SPEED
    #
    # 单电机：
    # #SPEED,1,0,720*3C
    #
    # 全电机：
    # #SPEED,1,0,360,360,360,0,360*E7
    #
    # 根据参数数量区分
    # ========================================================

    elif cmd_name == "SPEED":

        # 单电机
        if len(params) == 3:

            address, motor, speed = params

            return (
                _is_uint(address) and
                _is_motor_id(motor) and
                _is_uint(speed)
            )

        # 所有电机
        elif len(params) == 7:

            address = params[0]
            reserved = params[1]

            if not _is_uint(address):
                return False

            if not _is_uint(reserved):
                return False

            for speed in params[2:]:
                if not _is_uint(speed):
                    return False

            return True

        return False

    # ========================================================
    # 7. ENABLE
    #
    # 单个：
    # #ENABLE,1,2*AF
    #
    # 所有：
    # #ENABLE,1,0,10111*CD
    # ========================================================

    elif cmd_name == "ENABLE":

        if len(params) == 2:

            address, motor = params

            return (
                _is_uint(address) and
                _is_motor_id(motor)
            )

        elif len(params) == 3:

            address, reserved, value = params

            return (
                _is_uint(address) and
                _is_uint(reserved) and
                _is_binary_string(value)
            )

        return False

    # ========================================================
    # STOP / PAUSE
    # ========================================================

    elif cmd_name in ("STOP", "PAUSE"):

        # 单电机
        if len(params) == 2:

            address, motor = params

            return (
                _is_uint(address) and
                _is_motor_id(motor)
            )

        # 所有电机
        elif len(params) == 3:

            address, reserved, value = params

            return (
                _is_uint(address) and
                _is_uint(reserved) and
                _is_binary_string(value)
            )

        return False

    # ========================================================
    # SETAddr
    #
    # #SETAddr,1,2*6F
    # ========================================================

    elif cmd_name == "SETAddr":

        if len(params) != 2:
            return False

        address, new_address = params

        return (
            _is_uint(address) and
            _is_uint(new_address) and
            0 <= int(new_address) <= 65534
        )

    # ========================================================
    # SETBaudRate
    # ========================================================

    elif cmd_name == "SETBaudRate":

        if len(params) != 1:
            return False

        baudrate = params[0]

        return baudrate in {
            "4800",
            "9600",
            "19200",
            "38400",
            "57600",
            "115200",
        }

    # ========================================================
    # SETMotor
    #
    # #SETMotor,1,2,1.8,32,1200,500*09
    # ========================================================

    elif cmd_name == "SETMotor":

        if len(params) != 6:
            return False

        address, motor, step_angle, subdivision, run_current, pause_current = params

        return (
            _is_uint(address) and
            _is_motor_id(motor) and
            _is_float(step_angle) and
            _is_uint(subdivision) and
            _is_uint(run_current) and
            _is_uint(pause_current)
        )

    # ========================================================
    # SETSwitchMode
    # SETRunMode
    # SETEncoderMode
    # SETPulseSave
    # ========================================================

    elif cmd_name in (
        "SETSwitchMode",
        "SETRunMode",
        "SETEncoderMode",
        "SETPulseSave",
    ):

        if len(params) != 3:
            return False

        address, reserved, value = params

        if not _is_uint(address):
            return False

        if not _is_uint(reserved):
            return False

        if not _is_uint(value):
            return False

        # 这些命令实际允许的值不同
        if cmd_name == "SETSwitchMode":
            return int(value) in (0, 1, 2)

        if cmd_name == "SETRunMode":
            return int(value) in (0, 1)

        if cmd_name == "SETEncoderMode":
            return int(value) in (0, 1, 2)

        if cmd_name == "SETPulseSave":
            return int(value) in (0, 1)

    # ========================================================
    # SETEncoderLine
    #
    # #SETEncoderLine,1,0,1000,1000,1000,1000,1000*DB
    # ========================================================

    elif cmd_name == "SETEncoderLine":

        if len(params) != 7:
            return False

        address, reserved = params[:2]

        if not _is_uint(address):
            return False

        if not _is_uint(reserved):
            return False

        for value in params[2:]:
            if not _is_uint(value):
                return False

            if not 100 <= int(value) <= 3000:
                return False

        return True

    # ========================================================
    # SETAccele
    #
    # #SETAccele,1,0,100,100,100,100,100*E0
    # ========================================================

    elif cmd_name == "SETAccele":

        if len(params) != 7:
            return False

        address, reserved = params[:2]

        if not _is_uint(address):
            return False

        if not _is_uint(reserved):
            return False

        for value in params[2:]:

            if not _is_uint(value):
                return False

            if not 50 <= int(value) <= 2000:
                return False

        return True

    # ========================================================
    # Pulse
    # INNum
    # PULSEZero
    # INZero
    #
    # 单电机版本
    # ========================================================

    elif cmd_name in (
        "Pulse",
        "INNum",
        "INZero",
        "PULSEZero",
    ):

        if len(params) != 2:
            return False

        address, motor = params

        return (
            _is_uint(address) and
            _is_motor_id(motor)
        )

    # ========================================================
    # ALLPulse
    # ALLINNum
    #
    # #ALLPulse,1,0*E8
    # ========================================================

    elif cmd_name in (
        "ALLPulse",
        "ALLINNum",
    ):

        if len(params) != 2:
            return False

        address, reserved = params

        return (
            _is_uint(address) and
            _is_uint(reserved)
        )

    # ========================================================
    # ALL INZero / PULSEZero
    #
    # #INZero,1,0,11101*5D
    # #PULSEZero,1,0,11001*4E
    # ========================================================

    elif cmd_name in (
        "ALLINZero",
        "ALLPULSEZero",
    ):
        if len(params) != 3:
            return False

        address, reserved, value = params

        return (
            _is_uint(address) and
            _is_uint(reserved) and
            _is_binary_string(value)
        )

    # ========================================================
    # RunStatus
    # ========================================================

    elif cmd_name == "RunStatus":

        if len(params) != 2:
            return False

        address, motor = params

        return (
            _is_uint(address) and
            _is_motor_id(motor)
        )

    # ========================================================
    # ALLRunStatus
    # Error_Value
    # SwitchStatus
    # ========================================================

    elif cmd_name in (
        "ALLRunStatus",
        "Error_Value",
        "SwitchStatus",
    ):

        if len(params) != 2:
            return False

        address, reserved = params

        return (
            _is_uint(address) and
            _is_uint(reserved)
        )

    # --------------------------------------------------------
    # 未知命令
    # --------------------------------------------------------

    return False


# ============================================================
# Feedermotor
# ============================================================

def _validate_feedermotor_command(command: str) -> bool:
    """
    当前按照用户上传的 YT_LOCKER24 协议进行格式检查。

    注意：
    用户上传的文件实际是 YT_LOCKER24 路锁控板协议，
    如果真正的 feedermotor 协议与此不同，需要替换本方法。
    """

    # 该协议的指令格式为：
    #
    # YT+COMMAND=PARAMS
    #
    # 文档说明章节中的 CRC16 被省略，
    # 实际示例中可能带 *XXXX。
    #
    # 因此这里同时允许：
    #
    # YT+PING=1
    # YT+PING=1*XXXX

    match = re.fullmatch(
        r"YT\+([A-Z]+)(?:\?=|=)([^*]*)(?:\*([0-9A-Fa-f]{4}))?",
        command
    )

    if not match:
        return False

    cmd_name = match.group(1)
    param_string = match.group(2)

    params = param_string.split(",") if param_string else []

    # ========================================================
    # PING
    #
    # YT+PING=1
    # ========================================================

    if cmd_name == "PING":
        return (
            len(params) == 1 and
            _is_uint(params[0])
        )

    # ========================================================
    # REBOOT
    #
    # YT+REBOOT=1
    # ========================================================

    elif cmd_name == "REBOOT":
        return (
            len(params) == 1 and
            _is_uint(params[0])
        )

    # ========================================================
    # OPENLOCK
    #
    # YT+OPENLOCK=board_id,channel
    #
    # 或：
    #
    # YT+OPENLOCK=board_id,channel,overtime,mode,level,interval
    # ========================================================

    elif cmd_name == "OPENLOCK":

        if len(params) not in (2, 3, 4, 5, 6):
            return False

        if not _is_uint(params[0]):
            return False

        if not _is_channel(params[1]):
            return False

        # 后面的参数允许省略，但如果出现必须合法
        if len(params) >= 3:
            if not _is_uint(params[2]):
                return False

        if len(params) >= 4:
            if params[3] not in ("0", "1"):
                return False

        if len(params) >= 5:
            if params[4] not in ("0", "1"):
                return False

        if len(params) >= 6:
            if not _is_uint(params[5]):
                return False

        return True

    # ========================================================
    # GETFB
    #
    # YT+GETFB=board_id,channel
    # YT+GETFB=board_id,channel,mode
    # YT+GETFB=board_id,channel,mode,level
    # ========================================================

    elif cmd_name == "GETFB":

        if len(params) not in (2, 3, 4):
            return False

        if not _is_uint(params[0]):
            return False

        if not _is_channel(params[1]):
            return False

        if len(params) >= 3 and params[2] not in ("0", "1"):
            return False

        if len(params) >= 4 and params[3] not in ("0", "1"):
            return False

        return True

    # ========================================================
    # OUTPUT
    #
    # YT+OUTPUT=board,channel,enable
    # YT+OUTPUT=board,channel,enable,overtime
    # ========================================================

    elif cmd_name == "OUTPUT":

        if len(params) not in (3, 4):
            return False

        if not _is_uint(params[0]):
            return False

        if not _is_channel(params[1]):
            return False

        if params[2] not in ("0", "1"):
            return False

        if len(params) == 4 and not _is_uint(params[3]):
            return False

        return True

    # ========================================================
    # GETOUT
    # ========================================================

    elif cmd_name == "GETOUT":

        return (
            len(params) == 2 and
            _is_uint(params[0]) and
            _is_channel(params[1])
        )

    # ========================================================
    # PWM
    #
    # YT+PWM=board,channel,high,low
    # YT+PWM=board,channel,high,low,polarity,times
    # ========================================================

    elif cmd_name == "PWM":

        if len(params) not in (4, 6):
            return False

        if not _is_uint(params[0]):
            return False

        if not _is_channel(params[1]):
            return False

        if not _is_uint(params[2]):
            return False

        if not _is_uint(params[3]):
            return False

        if len(params) == 6:

            if params[4] not in ("0", "1"):
                return False

            if not _is_uint(params[5]):
                return False

        return True

    # ========================================================
    # CHECKSUM
    #
    # YT+CHECKSUM=board,enable
    #
    # 查询：
    #
    # YT+CHECKSUM?=board
    # ========================================================

    elif cmd_name == "CHECKSUM":

        if len(params) == 2:

            return (
                _is_uint(params[0]) and
                params[1] in ("0", "1")
            )

        elif len(params) == 1:

            return _is_uint(params[0])

        return False

    # ========================================================
    # BAUDRATE
    # ========================================================

    elif cmd_name == "BAUDRATE":

        if len(params) != 2:
            return False

        if not _is_uint(params[0]):
            return False

        # 文档给出的范围 9600 - 115200
        try:
            baudrate = int(params[1])
        except ValueError:
            return False

        return 9600 <= baudrate <= 115200

    # ========================================================
    # DEFLOCK
    #
    # 设置：
    # board,overtime,mode,level,interval
    #
    # 查询：
    # board
    # ========================================================

    elif cmd_name == "DEFLOCK":

        if len(params) == 1:
            return _is_uint(params[0])

        if len(params) != 5:
            return False

        board, overtime, mode, level, interval = params

        return (
            _is_uint(board) and
            _is_uint(overtime) and
            int(overtime) > 0 and
            mode in ("0", "1") and
            level in ("0", "1") and
            _is_uint(interval)
        )

    # ========================================================
    # LKREPORT
    #
    # 设置：
    # YT+LKREPORT=board,enable
    #
    # 查询：
    # YT+LKREPORT?=board
    # ========================================================

    elif cmd_name == "LKREPORT":

        if len(params) == 1:
            return _is_uint(params[0])

        if len(params) == 2:
            return (
                _is_uint(params[0]) and
                params[1] in ("0", "1")
            )

        return False

    return False


# ============================================================
# 通用参数检查
# ============================================================

def _is_uint(value: str) -> bool:
    """非负整数"""
    return bool(re.fullmatch(r"\d+", value))


def _is_int(value: str) -> bool:
    """整数，可正可负"""
    return bool(re.fullmatch(r"-?\d+", value))


def _is_float(value: str) -> bool:
    """浮点数，例如 1.8 / 2 / 0.5"""
    return bool(re.fullmatch(r"-?\d+(?:\.\d+)?", value))


def _is_motor_id(value: str) -> bool:
    """
    电机号。

    你的 stepmotor 是 5 路电机，
    所以电机号应该是 0~4。
    """

    if not _is_uint(value):
        return False

    motor_id = int(value)

    return 0 <= motor_id <= 4


def _is_binary_string(value: str) -> bool:
    """
    检查类似：
        10111
        10011
        00100
    """

    return bool(re.fullmatch(r"[01]+", value))


def _is_channel(value: str) -> bool:
    """
    锁控板通道格式：

        1
        1&3&5
        1-5
    """

    # 单通道
    if re.fullmatch(r"\d+", value):
        channel = int(value)
        return 1 <= channel <= 24

    # 多通道：1&3&5
    if re.fullmatch(r"\d+(?:&\d+)+", value):

        channels = value.split("&")

        return all(
            1 <= int(channel) <= 24
            for channel in channels
        )

    # 范围：1-5
    match = re.fullmatch(r"(\d+)-(\d+)", value)

    if match:

        start = int(match.group(1))
        end = int(match.group(2))

        return (
            1 <= start <= 24 and
            1 <= end <= 24 and
            start <= end
        )

    return False




def get_task_resources(task_name, pot_id=None):
    """
    根据动作组名称获取需要占用的全部电机资源。

    pot_id:
        1 或 2：锅动作组
        None：冰柜动作组
    """
    template = ACTION_PARAMS_KEYLIST.get(task_name)

    if template is None:
        raise ValueError(f"未知的动作组：{task_name}")

    if pot_id is not None:
        motor_resource_map = POT_MOTOR_RESOURCE_MAP.get(pot_id)

        if motor_resource_map is None:
            raise ValueError(f"无效的锅编号：{pot_id}")
    else:
        motor_resource_map = ICE_MOTOR_RESOURCE_MAP

    resources = set()

    def collect_resources(items):
        for item in items:

            # 并行动作组：递归收集内部所有动作的资源
            if item[0] == "parallel":
                if len(item) < 2 or not isinstance(item[1], list):
                    raise ValueError(
                        f"动作组 {task_name} 的 parallel 配置格式错误"
                    )

                collect_resources(item[1])
                continue

            # 普通动作
            motor_key = item[0]

            if motor_key not in motor_resource_map:
                raise ValueError(
                    f"动作组 {task_name} 中的电机标识 "
                    f"{motor_key} 没有对应的资源映射"
                )

            resources.add(motor_resource_map[motor_key])

            # 原有的备选动作资源收集逻辑
            if len(item) > 3 and isinstance(item[3], list):
                collect_resources(item[3])

    collect_resources(template)

    return resources



def get_task_resources_bystep(task_name, index, pot_id=None):
    """
    根据任务名称和单步序号，获取当前步骤需要占用的电机资源。

    支持：
        1. 普通单轴动作
        2. parallel 并行动作组
        3. 第四个字段中的备选动作
    """

    template = ACTION_PARAMS_KEYLIST.get(task_name)

    if template is None:
        raise ValueError(f"未知的动作组：{task_name}")

    if index < 0 or index >= len(template):
        raise IndexError(f"动作组 {task_name} 的序号无效：{index}")

    if pot_id is not None:
        motor_resource_map = POT_MOTOR_RESOURCE_MAP.get(pot_id)

        if motor_resource_map is None:
            raise ValueError(f"无效的锅编号：{pot_id}")
    else:
        motor_resource_map = ICE_MOTOR_RESOURCE_MAP

    resources = set()

    def collect_resources(items):
        for item in items:

            # 并行动作组
            if item[0] == "parallel":

                if len(item) < 2 or not isinstance(item[1], list):
                    raise ValueError(
                        f"任务 {task_name} 中存在无效的 parallel 动作配置"
                    )

                collect_resources(item[1])
                continue

            # 普通动作
            motor_key = item[0]

            if motor_key not in motor_resource_map:
                raise ValueError(
                    f"任务 {task_name} 中的电机标识 "
                    f"{motor_key} 没有对应的资源映射"
                )

            resources.add(motor_resource_map[motor_key])

            # 第四个字段：备选动作
            if len(item) > 3 and isinstance(item[3], list):
                collect_resources(item[3])

    collect_resources([template[index]])

    return resources


def get_step_from_task(task, index):
    """
    根据序号获取单步任务
    返回结构与原任务一致
    """
    if index < 0 or index >= len(task):
        return []

    return [task[index]]




def comb_multitask_one(tasks):
    """
    将多个任务合并为一个连续任务
    """
    result = []

    for task in tasks:
        result.extend(task)

    return result



def translate_step_command(command: str , boardid :int) -> str:
    try:
        command = command.strip().split("*")[0]
        temp = command.split(",")
        motorid = int(temp[2]) 

        if boardid == BOARDTYPE_STEP:
            axis_info = f"{STEP_MOTORID_NAME_MAP[motorid]}轴"
        elif boardid == BOARDTYPE_ICE:
            axis_info = f"{ICE_MOTORID_NAME_MAP[motorid]}轴"    
        else:
            axis_info = "未知轴"     

        if command.startswith("#RUN,"):
            parts = command.split(",")

            motor_id = int(parts[2])
            pulses = int(parts[3])
            speed = int(parts[4])

            position = round(-pulses / (128 * 200), 2)
            direction = "右移" if position > 0 else "左移"

            return f"{axis_info}{direction}{abs(position)}，速度{speed}"

        elif command.startswith("#ORGRST,"):
            motor_id = int(command.split(",")[2])
            return f"{axis_info}回零"

        return "默认指令"

    except (ValueError, IndexError):
        return "指令格式错误"



def calculate_parallel_speeds(actions, current_positions, reference_motor="z"):
    """
    以指定基准轴的最大速度为基准，计算其他轴的同步速度。

    reference_motor:
        默认 z，作为时间基准轴。
    """

    if not actions:
        raise ValueError("并行动作列表不能为空")

    motor_data = {}

    for motor_key, action_name, dotype in actions:

        if dotype != "go":
            raise ValueError(f"并行动作暂不支持：{dotype}")

        current_position = current_positions.get(motor_key)

        if current_position is None:
            raise ValueError(f"电机 {motor_key} 当前位置信息不存在")

        params = ACTION_PARAMS_CONFIG.get(action_name)

        if params is None:
            raise ValueError(f"动作参数不存在：{action_name}")

        target = params.get("target")

        if target is None:
            raise ValueError(f"电机 {motor_key} 缺少目标位置")

        distance = abs(target - current_position)

        motor_data[motor_key] = {
            "distance": distance,
            "max_speed": params.get("speed")
        }

    # 获取基准轴
    reference = motor_data.get(reference_motor)

    if reference is None:
        raise ValueError(f"并行动作中不存在基准轴：{reference_motor}")

    reference_speed = reference["max_speed"]

    if reference_speed is None or reference_speed <= 0:
        raise ValueError(f"基准轴 {reference_motor} 的最大速度无效")

    if reference["distance"] == 0:
        raise ValueError(f"基准轴 {reference_motor} 当前已经处于目标位置")

    # 根据基准轴计算统一时间
    total_time = reference["distance"] * 360 / reference_speed

    result = {}

    for motor_key, data in motor_data.items():

        if data["distance"] == 0:
            result[motor_key] = 0
            continue

        speed = data["distance"] * 360 / total_time

        result[motor_key] = round(speed, 2)

    print(f"基准轴：{reference_motor}")
    print(f"基准轴最大速度：{reference_speed}")
    print(f"并行动作理论总时间：{total_time:.3f} 秒")
    print(f"并行动作同步速度：{result}")

    return result



def calculate_task_parallel_speeds(task_name, parallel_index, current_positions):
    """
    根据任务名称和并行动作组索引，计算三轴同步速度。

    参数：
        task_name: 任务名称
        parallel_index: 并行动作组在任务列表中的索引
        current_positions: 各轴当前电机圈数

    返回：
        各轴同步速度字典
    """

    task = ACTION_PARAMS_KEYLIST.get(task_name)

    if task is None:
        raise ValueError(f"任务不存在：{task_name}")

    if parallel_index < 0 or parallel_index >= len(task):
        raise IndexError(f"动作组索引越界：{parallel_index}")

    item = task[parallel_index]

    if not isinstance(item, tuple) or len(item) < 2 or item[0] != "parallel":
        raise ValueError(
            f"任务 {task_name} 的第 {parallel_index} 项不是并行动作组"
        )

    actions = item[1]

    return calculate_parallel_speeds(
        actions=actions,
        current_positions=current_positions
    )


def get_motor_position(boardid,motorid):
    from lib.newstructure.system_runtime import system
    return system["motors"][BOARDID_NAME_MAP[boardid]][motorid].get_current_pos()

def get_motor_homestatus(boardid,motorid):
    from lib.newstructure.system_runtime import system
    return system["motors"][BOARDID_NAME_MAP[boardid]][motorid].homed