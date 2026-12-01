from abc import ABC, abstractmethod
from typing import List,Tuple,Type, Union
from lib.newstructure.constant import *
from lib.newstructure.tools import CRCUtil
from lib.newstructure.tools import parse_motor_pulses,parse_motor_status,parse_all_motor_pulses,parse_all_motor_status
import time

class ProtocolBase(ABC):
    @abstractmethod
    def build_command(self, command: str, params: List[str]) -> str:
        pass
    def parse_response(self, command:str,response: str) -> Tuple[bool, str, List[str]]:
        pass

class StepProtocol(ProtocolBase):
    def build_command(self, command: str, params: List[str] = None) -> str:
        cmd_str = f"#{command}"
        if params:
            cmd_str += f",{','.join(params)}"

            # 计算LRC校验码，这里要计算从 # 到 * 之间的字符的累加和
        lrc = CRCUtil.lrc(cmd_str + "*")  # 包含 * 进行校验
        cmd_str += f"*{lrc}"
        print(f"将构建命令串(带上LRC): {cmd_str}")
        return cmd_str
    def parse_response(self, command:str, response: str) -> Tuple[bool, str, List[str]]:
        status = None
        if command == "RunStatus":
            status = parse_motor_status(response)
            if status is None:
                print("电机状态解析失败")
                return False, "ERROR",["单电机状态解析失败","Fail"]
        elif command == "Pulse":   
            status = parse_motor_pulses(response)
            if status is None:
                print("电机脉冲数解析失败")
                return False,"ERROR", ["单电机状态解析失败","Fail"] 
        elif command == "ALLPulse":
            status = parse_all_motor_pulses(response)
            if status is None:
                print("电机脉冲数解析失败")
                return False,"ERROR", ["所有电机状态解析失败","Fail"] 
        elif command == "ALLRunStatus":
            status = parse_all_motor_status(response)
            if status is None:
                print("电机脉冲数解析失败")
                return False,"ERROR", ["所有电机状态解析失败","Fail"]     

        else:
            # 检查是否是成功响应
            if response.endswith("OK"):
                # 提取命令和参数（去掉 # 和 *OK）
                content = response[1:-3]  # 去掉 # 和 *OK
                parts = content.split(',')  # 分割命令和参数
                cmd = parts[0]  # 命令部分
                params = parts[1:]  # 剩下的是参数
                return True, cmd, params

            # 检查是否是失败响应
            if response.endswith("NG"):
                # 提取命令和参数（去掉 # 和 *NG）
                content = response[1:-3]  # 去掉 # 和 *NG
                parts = content.split(',')  # 分割命令和参数
                cmd = parts[0]  # 命令部分
                params = parts[1:]  # 剩下的是参数
                return False, cmd, params
        
        # 如果不是 OK 或 NG，返回 INVALID
        return True, command, [status]                


class FeederProtocol(ProtocolBase):
    """
    新版 WKLY 二进制锁控协议。

    帧格式：
    WKLY + 帧长度 + 板地址 + 指令字 + 数据域 + XOR

    注意：build_command 返回 bytes，不再返回 ASCII 字符串。
    """
    binary_mode = True

    HEADER = bytes([0x57, 0x4B, 0x4C, 0x59])

    CMD_OPENLOCK = 0x82
    CMD_GETFB = 0x83
    CMD_GETALLFB = 0x84
    CMD_DOOR_CHANGED = 0x85
    CMD_OPEN_ALL = 0x86
    CMD_OPEN_MULTIPLE = 0x87
    CMD_OUTPUT_ON = 0x88
    CMD_OUTPUT_OFF = 0x89
    CMD_OPEN_SIMULTANEOUS = 0x93
    CMD_OPENLOCK_TIME = 0x94
    CMD_MULTI_OUTPUT = 0x95
    CMD_DOOR_UPLOAD_ENABLE = 0x55

    COMMAND_MAP = {
        "OPENLOCK": CMD_OPENLOCK,
        "GETFB": CMD_GETFB,
        "GETALLFB": CMD_GETALLFB,
        "OPEN_ALL": CMD_OPEN_ALL,
        "OPEN_MULTIPLE": CMD_OPEN_MULTIPLE,
        "OUTPUT_ON": CMD_OUTPUT_ON,
        "OUTPUT_OFF": CMD_OUTPUT_OFF,
        "OPEN_SIMULTANEOUS": CMD_OPEN_SIMULTANEOUS,
        "OPENLOCK_TIME": CMD_OPENLOCK_TIME,
        "MULTI_OUTPUT": CMD_MULTI_OUTPUT,
        "DOOR_UPLOAD_ENABLE": CMD_DOOR_UPLOAD_ENABLE,
    }

    @staticmethod
    def _to_int(value) -> int:
        """将十进制字符串、整数或 0x 开头的字符串转换为整数。"""
        if isinstance(value, int):
            return value
        return int(str(value), 0)

    @staticmethod
    def _xor(data: bytes) -> int:
        result = 0
        for value in data:
            result ^= value
        return result

    def build_command(
        self,
        command: str,
        params: List[str] = None
    ) -> bytes:
        """
        根据指令名称和参数生成完整二进制帧。

        params 约定：
        OPENLOCK:           [board_id, channel]
        GETFB:               [board_id, channel]
        GETALLFB:            [board_id]
        OPEN_ALL:            [board_id]
        OPEN_MULTIPLE:       [board_id, channel1, channel2, ...]
        OUTPUT_ON/OFF:       [board_id, channel]
        OPEN_SIMULTANEOUS:   [board_id, channel1, channel2, ...]
        OPENLOCK_TIME:       [board_id, milliseconds, channel1, ...]
        MULTI_OUTPUT:        [board_id, state, channel1, channel2, ...]
        DOOR_UPLOAD_ENABLE:  [board_id, 0或1]
        """

        params = params or []

        if command not in self.COMMAND_MAP:
            raise ValueError(f"不支持的锁控指令: {command}")

        cmd = self.COMMAND_MAP[command]

        if not params:
            raise ValueError(f"{command} 缺少板地址参数")

        board_id = self._to_int(params[0])

        if not 0 <= board_id <= 0xFF:
            raise ValueError("board_id 必须在 0～255 之间")

        args = [self._to_int(value) for value in params[1:]]

        # 根据指令组装数据域
        if cmd in (self.CMD_GETALLFB, self.CMD_OPEN_ALL):
            data = []

        elif cmd in (self.CMD_OPENLOCK, self.CMD_GETFB,
                     self.CMD_OUTPUT_ON, self.CMD_OUTPUT_OFF):
            if len(args) != 1:
                raise ValueError(f"{command} 需要一个通道号")
            data = args

        elif cmd in (self.CMD_OPEN_MULTIPLE,
                     self.CMD_OPEN_SIMULTANEOUS):
            if not args:
                raise ValueError(f"{command} 至少需要一个通道号")
            if len(args) > 255:
                raise ValueError("通道数量不能超过 255")
            data = [len(args)] + args

        elif cmd == self.CMD_OPENLOCK_TIME:
            if len(args) < 2:
                raise ValueError("OPENLOCK_TIME 需要持续时间和至少一个通道号")

            milliseconds = args[0]
            channels = args[1:]

            if not 1 <= milliseconds <= 65535:
                raise ValueError("开锁时间必须在 1～65535 毫秒之间")
            if len(channels) > 255:
                raise ValueError("通道数量不能超过 255")

            data = [
                (milliseconds >> 8) & 0xFF,
                milliseconds & 0xFF,
                len(channels),
                *channels
            ]

        elif cmd == self.CMD_MULTI_OUTPUT:
            if len(args) < 2:
                raise ValueError("MULTI_OUTPUT 需要状态和至少一个通道号")

            state = args[0]
            channels = args[1:]

            if state not in (0, 1):
                raise ValueError("输出状态只能是 0（关闭）或 1（启动）")
            if len(channels) > 255:
                raise ValueError("通道数量不能超过 255")

            data = [state, len(channels), *channels]

        elif cmd == self.CMD_DOOR_UPLOAD_ENABLE:
            if len(args) != 1 or args[0] not in (0, 1):
                raise ValueError("门状态上传使能参数必须为 0 或 1")
            data = args

        else:
            raise ValueError(f"{command} 尚未实现数据域组装")

        if any(not 0 <= value <= 0xFF for value in data):
            raise ValueError("数据域中的每个字节必须在 0～255 之间")

        # 长度包括起始符、长度、地址、指令、数据域和校验字节
        frame_length = 4 + 1 + 1 + 1 + len(data) + 1

        if not 8 <= frame_length <= 255:
            raise ValueError(f"帧长度超出协议范围: {frame_length}")

        frame = (
            self.HEADER
            + bytes([frame_length, board_id, cmd])
            + bytes(data)
        )

        checksum = self._xor(frame)
        frame += bytes([checksum])

        print(
            f"构建锁控命令: {command}, "
            f"数据帧: {frame.hex(' ').upper()}"
        )

        return frame

    def parse_response(
        self,
        command: str,
        response: Union[bytes, bytearray, str]
    ) -> Tuple[bool, str, List[str]]:
        """
        解析二进制响应。

        返回格式与旧协议一致：
        (success, command, params)

        params 中的字节转换成十进制字符串。
        """

        if isinstance(response, str):
            # 兼容以 latin-1 一对一映射保存原始字节的情况。
            # 如果上层已经用 UTF-8 等方式解码二进制数据，
            # 必须先修改上层，不能在这里恢复丢失的字节。
            response = response.encode("latin-1")

        response = bytes(response)

        if len(response) < 8:
            return False, "INVALID", []

        if not response.startswith(self.HEADER):
            return False, "INVALID", []

        frame_length = response[4]

        if frame_length != len(response):
            return False, "INVALID", []

        if self._xor(response[:-1]) != response[-1]:
            return False, "INVALID", []

        board_id = response[5]
        cmd = response[6]
        data = list(response[7:-1])

        # 主动上传的门状态变化，不是普通命令应答。
        if cmd == self.CMD_DOOR_CHANGED:
            if len(data) != 2:
                return False, "INVALID", []
            return True, "DOOR_CHANGED", [
                str(board_id),
                str(data[0]),  # 通道号
                str(data[1]),  # 锁状态
            ]

        command_names = {
            value: key for key, value in self.COMMAND_MAP.items()
        }
        response_command = command_names.get(cmd, f"0x{cmd:02X}")

        # 状态字节是所有普通命令应答的数据域第一个字节。
        if not data:
            return False, response_command, []

        status = data[0]

        if status != 0:
            return False, response_command, [str(status)]

        # 不同指令的应答数据域结构不同。
        if cmd in (self.CMD_OPENLOCK, self.CMD_GETFB):
            # 状态 + 通道号 + 锁状态
            if len(data) != 3:
                return False, "INVALID", []
            params = [str(data[1]), str(data[2])]

        elif cmd == self.CMD_GETALLFB:
            # 状态 + 锁数量 + 每个通道的状态
            if len(data) < 2:
                return False, "INVALID", []
            count = data[1]
            if len(data) != count + 2:
                return False, "INVALID", []
            params = [str(count)] + [str(v) for v in data[2:]]

        elif cmd in (self.CMD_OUTPUT_ON, self.CMD_OUTPUT_OFF):
            # 文档示例响应：状态 + 通道号
            if len(data) != 2:
                return False, "INVALID", []
            params = [str(data[1])]

        else:
            # 其他控制命令通常只返回状态字节。
            if len(data) != 1:
                return False, "INVALID", []
            params = []

        return True, response_command, params

    @classmethod
    def read_frame(cls, ser, timeout: float = 1.0) -> bytes:
        """WKLY: WKLY + 长度 + 地址 + 指令 + 数据 + XOR（沿用原实现）"""

        header = ser.read(5)                          # ← self.serial_conn → ser
        if len(header) != 5:
            return b""                                # ← 抛出改为返回空，交给上层统一判定

        if header[:4] != cls.HEADER:
            raise ValueError(f"无效帧头: {header.hex(' ').upper()}")

        frame_length = header[4]
        if frame_length < 8:
            raise ValueError(f"无效帧长度: {frame_length}")

        tail = ser.read(frame_length - 5)
        if len(tail) != frame_length - 5:
            return b""

        return header + tail

    

class SpinerProtocol(ProtocolBase):
    
    def build_command(self, command: str, params: List[str] = None) -> str:
         cmd_str = f"#{command}"
         if params:
             cmd_str += f",{','.join(params)}"
 
             # 计算LRC校验码，这里要计算从 # 到 * 之间的字符的累加和
         lrc = CRCUtil.lrc(cmd_str + "*")  # 包含 * 进行校验
         cmd_str += f"*{lrc}"
         print(f"将构建命令串(带上LRC): {cmd_str}")
         return cmd_str
    def parse_response(self, command:str, response: str) -> Tuple[bool, str, List[str]]:
         if command == "RunStatus":
             status = parse_motor_status(response)
             if status is None:
                 print("电机状态解析失败")
                 return False, "ERROR",["单电机状态解析失败","Fail"]
             
             return True, command, [status]
         else:
             # 检查是否是成功响应
             if response.endswith("OK"):
                 # 提取命令和参数（去掉 # 和 *OK）
                 content = response[1:-3]  # 去掉 # 和 *OK
                 parts = content.split(',')  # 分割命令和参数
                 cmd = parts[0]  # 命令部分
                 params = parts[1:]  # 剩下的是参数
                 return True, cmd, params
 
             # 检查是否是失败响应
             if response.endswith("NG"):
                 # 提取命令和参数（去掉 # 和 *NG）
                 content = response[1:-3]  # 去掉 # 和 *NG
                 parts = content.split(',')  # 分割命令和参数
                 cmd = parts[0]  # 命令部分
                 params = parts[1:]  # 剩下的是参数
                 return False, cmd, params
         
         # 如果不是 OK 或 NG，返回 INVALID
         return False, "INVALID", []


class HeaterProtocol(ProtocolBase):
    """
    加热板（感应加热 / 220V继电器 / 风扇）二进制协议。

    ── PC → 板 ──────────────────────────────────────────────
        [板号][设备号][wr][cmd][数据...][校验][0x7E]

        板号    : 0x02（= 固件里的 BOARD_ID，也是 CAN 标准帧 ID）
        设备号  : 0x00 感应加热 | 0x01 220V继电器 | 0x02 风扇
        wr      : 0x01 写（固件不校验 wr，统一按写处理）
        cmd     : 固件未使用，固定 0x00
        校验    : 前面所有字节累加后取反  (0xFF & ~sum)
        0x7E    : 帧尾；数据/校验中出现 0x7E / 0x7D 必须转义
                  0x7E → 0x7D 0x5E
                  0x7D → 0x7D 0x5D

    ── 板 → PC ──────────────────────────────────────────────
        [板号][设备号][0x02][cmd][数据...][校验][0x7E]
        wr 固定回 0x02（应答）。

    ── 应答中 value 的语义（重要）────────────────────────────
        HEAT  : 固件恒返回 1，只是 ack，不代表当前功率
        RELAY : 固件恒返回 1，只是 ack，不代表继电器状态
        FAN   : 返回真实状态（1 开 / 0 关）

    ── 其它约束 ─────────────────────────────────────────────
        · 固件不区分 wr，查询帧也会被执行（别拿 wr=0 去探板子）
        · 未回包的命令不能超过 7 条（固件内存池 7 块，第 8 条会崩）
        · 固件上电/复位后 PWM 可能处于打开状态，连接后先发 HEAT 0
    """

    binary_mode = True

    FRAME_TAIL = 0x7E
    FRAME_ESC = 0x7D
    ESC_XOR = 0x20

    WRITE = 0x01
    REPLY = 0x02

    DEVICE_HEAT = 0x00
    DEVICE_RELAY = 0x01
    DEVICE_FAN = 0x02

    COMMAND_MAP = {
        "HEAT": DEVICE_HEAT,
        "RELAY": DEVICE_RELAY,
        "FAN": DEVICE_FAN,
    }

    DEVICE_NAMES = {
        DEVICE_HEAT: "HEAT",
        DEVICE_RELAY: "RELAY",
        DEVICE_FAN: "FAN",
    }

    MAX_POWER_LEVEL = 19

    # 与固件 power_fre_tab[20] 完全一致：f = 24MHz / (2 * reload)
    POWER_RELOAD = (
        0, 400, 427, 461, 480, 512, 532, 544, 556, 563,
        571, 580, 585, 600, 615, 623, 630, 637, 645, 650,
    )

    DEFAULT_BOARD_ADDR = 0x02

    def __init__(self, board_addr: int = DEFAULT_BOARD_ADDR, strict_board: bool = True):
        """
        :param board_addr : 板号，默认 0x02
        :param strict_board: True 时校验应答板号必须等于 board_addr
        """
        self.board_addr = board_addr & 0xFF
        self.strict_board = strict_board

    # ------------------------------------------------------------------ 工具
    @staticmethod
    def _to_int(raw) -> int:
        if isinstance(raw, int):
            return raw
        text = str(raw).strip()
        try:
            return int(text, 0)
        except ValueError:
            return int(text, 10)

    @staticmethod
    def _checksum(data: bytes) -> int:
        return (~sum(data)) & 0xFF

    def _escape(self, data: bytes) -> bytes:
        out = bytearray()
        for b in data:
            if b in (self.FRAME_TAIL, self.FRAME_ESC):
                out += bytes((self.FRAME_ESC, b ^ self.ESC_XOR))
            else:
                out.append(b)
        return bytes(out)

    def _unescape(self, data: bytes) -> bytes:
        out = bytearray()
        i = 0
        while i < len(data):
            b = data[i]
            if b == self.FRAME_ESC:
                i += 1
                if i >= len(data):
                    raise ValueError("转义序列不完整")
                out.append(data[i] ^ self.ESC_XOR)
            elif b == self.FRAME_TAIL:
                raise ValueError("数据域中出现未转义的 0x7E")
            else:
                out.append(b)
            i += 1
        return bytes(out)

    @classmethod
    def level_frequency(cls, level: int) -> float:
        """返回该档位对应的开关频率（Hz），0 档返回 0。"""
        level = int(level)
        if not 0 <= level < len(cls.POWER_RELOAD):
            raise ValueError(f"档位越界: {level}")
        reload = cls.POWER_RELOAD[level]
        return 0.0 if reload == 0 else 24_000_000 / (2 * reload)

    # ------------------------------------------------------------- 参数解析
    def _parse_power_level(self, params: List[str]) -> int:
        if len(params) != 1:
            raise ValueError("HEAT 需要且只需要 1 个参数：功率档位 0~19")
        raw = str(params[0]).strip().lower()
        if raw in ("off", "close", "stop", "false"):
            return 0
        level = self._to_int(raw)
        if level < 0:
            raise ValueError("功率档位不能为负数")
        if level > self.MAX_POWER_LEVEL:
            print(f"警告: 档位 {level} 超出 0~{self.MAX_POWER_LEVEL}，已钳位")
            level = self.MAX_POWER_LEVEL
        return level

    def _parse_switch(self, name: str, params: List[str]) -> int:
        if len(params) != 1:
            raise ValueError(f"{name} 需要且只需要 1 个参数：0/1（或 on/off）")
        raw = str(params[0]).strip().lower()
        if raw in ("1", "on", "true", "open", "start"):
            return 1
        if raw in ("0", "off", "false", "close", "stop"):
            return 0
        raise ValueError(f"{name} 开关参数非法: {params[0]}")

    # ------------------------------------------------------------------ 组帧
    def build_command(self, command: str, params: List[str] = None) -> bytes:
        """
        生成完整二进制帧（含转义与 0x7E 帧尾）。

        HEAT   params=[档位]   0~19，0 为关闭
        RELAY  params=[0|1]    0 关 / 1 开
        FAN    params=[0|1]    0 关 / 1 开
        """
        params = list(params or [])
        name = (command or "").strip().upper()

        if name not in self.COMMAND_MAP:
            raise ValueError(f"不支持的加热板指令: {command}（支持 HEAT / RELAY / FAN）")

        device = self.COMMAND_MAP[name]
        value = self._parse_power_level(params) if name == "HEAT" \
            else self._parse_switch(name, params)

        payload = bytes([self.board_addr, device, self.WRITE, 0x00, value])
        checksum = self._checksum(payload)

        frame = self._escape(payload + bytes([checksum])) + bytes([self.FRAME_TAIL])

        print(
            f"构建加热板命令: {name}, 设备号: 0x{device:02X}, 值: {value}, "
            f"帧: {frame.hex(' ').upper()}"
        )
        return frame

    # ------------------------------------------------------------------ 解帧
    def parse_response(
        self,
        command: str,
        response: Union[bytes, bytearray, str]
    ) -> Tuple[bool, str, List[str]]:
        """
        解析应答。返回 (success, command_name, params)。

        command_name 一定返回大写规范名（HEAT / RELAY / FAN），
        与 build_command 传入的 command 对应，便于上层做：
            if resp_cmd != command: ...
        """
        name = (command or "").strip().upper()

        if isinstance(response, str):
            # 二进制帧不能用 utf-8 解码，按 latin-1 一对一映射还原
            response = response.encode("latin-1")

        frame = bytes(response or b"")

        if not frame:
            return False, "INVALID", ["空响应（超时？）"]

        if frame[-1] != self.FRAME_TAIL:
            return False, "INVALID", [f"缺少帧尾 0x7E: {frame.hex(' ').upper()}"]

        if len(frame) < 6:
            return False, "INVALID", [f"帧过短: {frame.hex(' ').upper()}"]

        try:
            body = self._unescape(frame[:-1])
        except ValueError as exc:
            return False, "INVALID", [f"转义解析失败: {exc}"]

        if len(body) < 5:
            return False, "INVALID", [f"帧长度不足: {body.hex(' ').upper()}"]

        if self._checksum(body[:-1]) != body[-1]:
            return False, "INVALID", [f"校验失败: {frame.hex(' ').upper()}"]

        board, device, wr, cmd = body[0], body[1], body[2], body[3]
        data = list(body[4:-1])

        if wr != self.REPLY:
            return False, "INVALID", [f"不是应答帧 (wr=0x{wr:02X})，可能是总线回显"]

        if self.strict_board and board != self.board_addr:
            return False, "INVALID", [
                f"板号不匹配: 0x{board:02X} != 0x{self.board_addr:02X}"
            ]

        resp_cmd = self.DEVICE_NAMES.get(device, f"0x{device:02X}")

        if resp_cmd != name:
            return False, resp_cmd, [
                f"响应类型不匹配: 期望 {name}, 实际 {resp_cmd}"
            ]

        # HEAT / RELAY 的 data[0] 恒为 1（ack），FAN 为真实状态
        params = [str(data[0])] if data else []
        return True, resp_cmd, params

    # ------------------------------------------------------- 串口读帧（备用）
    @classmethod
    def read_frame(cls, ser, timeout: float = 0.5) -> bytes:
        old_timeout, ser.timeout = ser.timeout, 0.02      # ← 关键就这行
        try:
            deadline = time.time() + timeout
            buf, tail = bytearray(), bytes([cls.FRAME_TAIL])
            while time.time() < deadline:
                chunk = ser.read(64)          # 最多阻塞 20ms，不是 1s
                if not chunk:
                    continue
                buf += chunk
                idx = buf.find(tail)
                if idx >= 0:
                    return bytes(buf[:idx + 1])
            return b""
        finally:
            ser.timeout = old_timeout      # 恢复，别影响别的协议



class ProtocolFactory:
    _registry = {}

    @classmethod
    def register(cls, board_id: int, protocol_cls: Type):
        """
        注册协议类
        """
        cls._registry[board_id] = protocol_cls

    @classmethod
    def create(cls, board_id: int):
        """
        创建协议实例
        """
        protocol_cls = cls._registry.get(board_id)

        if not protocol_cls:
            raise ValueError(f"未知的协议类型: {board_id}")

        return protocol_cls()
    
ProtocolFactory.register(BOARDTYPE_FEEDER, FeederProtocol)
ProtocolFactory.register(BOARDTYPE_STEP, StepProtocol)    
ProtocolFactory.register(BOARDTYPE_SPIN, SpinerProtocol)    
ProtocolFactory.register(BOARDTYPE_ICE, StepProtocol)    
ProtocolFactory.register(BOARDTYPE_HEAT, HeaterProtocol)
