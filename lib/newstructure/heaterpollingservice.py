
import threading
import time
import random

from lib.newstructure.tools import is_dev_mode


class HeaterPollingService:

    def __init__(self, rs485, websocket_server, interval=0.5):

        self.rs485 = rs485
        self.websocket_server = websocket_server

        self.board_id = getattr(rs485, "board_id", None)

        self.interval = interval
        self.running = False

        # 五项数据缓存
        self.heater_data = {
            "power": 0,
            "temp": 0,
            "input": 0,
            "output": 0,
            "error": 0
        }

        # 当前正在执行的指令，避免重复提交
        self.inflight = set()

        self.lock = threading.Lock()

        # 指令与前端字段映射
        self.poll_commands = {
            "READ_POWER": "power",
            "READ_TEMP": "temp",
            "READ_CURRENT": "input",
            "READ_OUTPUT_CURRENT": "output",
            "READ_ERROR": "error"
        }

    # =========================
    # 启动 / 停止
    # =========================

    def start(self):

        if self.running:
            return

        self.running = True

        threading.Thread(
            target=self._loop,
            daemon=True
        ).start()

        print("加热板轮询服务已启动")

    def stop(self):

        if not self.running:
            return

        self.running = False

        print("加热板轮询服务已停止")

    # =========================
    # 主循环
    # =========================

    def _loop(self):

        while self.running:

            try:

                # 开发模式模拟
                if is_dev_mode():

                    self.dev_handle_heater_data()

                else:

                    self._poll_all()

            except Exception as e:

                print(f"加热板轮询异常: {e}")

            time.sleep(self.interval)

    # =========================
    # 轮询所有数据
    # =========================

    def _poll_all(self):

        for command in self.poll_commands:

            if not self.running:
                break

            with self.lock:

                # 避免上一轮同一指令尚未返回
                if command in self.inflight:
                    continue

                self.inflight.add(command)

            try:

                self.rs485.execute_command_async(
                    command,
                    [],
                    callback=lambda cmd, success, resp, name=command:
                        self._on_heater_data(name, success, resp)
                )

            except Exception as e:

                with self.lock:
                    self.inflight.discard(command)

                print(f"加热板指令 {command} 发送异常: {e}")

    # =========================
    # 数据回调
    # =========================

    def _on_heater_data(self, command, success, resp):

        with self.lock:

            self.inflight.discard(command)

        if not success:

            print(f"加热板读取失败: {command}, {resp}")
            return

        try:

            # 提取寄存器数据
            value = self._extract_value(resp)

            if value is None:

                print(f"加热板返回数据无效: {command}, {resp}")
                return

            # 更新对应字段
            field = self.poll_commands.get(command)

            if field is None:
                return

            with self.lock:

                self.heater_data[field] = value

                # 复制完整数据快照
                data = self.heater_data.copy()

            print(
                f"加热板数据更新: "
                f"{field}={value}"
            )

            # 发送前端
            self._send_to_frontend(data)

        except Exception as e:

            print(
                f"处理加热板数据异常: "
                f"{command}, {e}"
            )

    # =========================
    # 提取返回数值
    # =========================

    @staticmethod
    def _extract_value(resp):

        if resp is None:
            return None

        if isinstance(resp, (list, tuple)):

            if not resp:
                return None

            value = resp[0]

        else:

            value = resp

        try:

            return int(str(value).strip(), 0)

        except (ValueError, TypeError):

            try:
                return int(str(value).strip(), 10)

            except (ValueError, TypeError):
                return None

    # =========================
    # WebSocket 前端推送
    # =========================

    def _send_to_frontend(self, data):

        ws_data = [{
            "type": "heaterinfo",
            "info": data
        }]

        self.websocket_server.send(ws_data)

    # =========================
    # 判断板子是否在线
    # =========================

    def is_active(self, timeout=1.0):

        if is_dev_mode():
            return True

        event = threading.Event()

        result = {
            "active": False
        }

        def callback(command, success, resp):

            if success and self._extract_value(resp) is not None:

                result["active"] = True

            event.set()

        try:

            self.rs485.execute_command_async(
                "READ_POWER",
                [],
                callback=callback
            )

            if not event.wait(timeout):

                print("加热板联通检测超时")
                return False

            if not result["active"]:

                print("加热板无响应或通信失败")
                return False

            print("加热板联通正常")

            return True

        except Exception as e:

            print(f"加热板联通检测异常: {e}")

            return False

    # =========================
    # 开发模式模拟数据
    # =========================

    def dev_handle_heater_data(self):

        data = {
            "power": random.randint(20, 100),
            "temp": random.randint(30, 100),
            "input": random.randint(0, 30),
            "output": random.randint(0, 300),
            "error": 0
        }

        with self.lock:

            self.heater_data.update(data)

            snapshot = self.heater_data.copy()

        self._send_to_frontend(snapshot)
