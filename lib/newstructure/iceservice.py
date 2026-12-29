import uuid
from lib.newstructure.tools import get_task_resources,get_task_resources_bystep
from lib.newstructure.runtime import runtime
from lib.newstructure.constant import *

#多动作使用task,单动作使用action
class IceService:
    def __init__(self,system,resource_manager):
        self.system = system
        self.resource_manager = resource_manager
        #关键：动作注册表
        self.action_map = {
            "go":self._go_action,
            "pause":self._pause_action,
            "stop":self._stop_action,
            "reset":self._resetzero_action,
            "resetboth":self._resetzeroboth_action,
            "runlong":self._runlong_action,
            "goinout":self._goinout_action,
            "handzero":self._handzero_action,
            "icedc_longon":self._icedc_longon,
            "icedc_longoff":self._icedc_longoff
        }

        
    def check_workable(self):
        state = self.system["state"]
        # 系统脏状态
        if state["dirty"]:
            return False,"系统被异常终止，请检查后重新启动"

        # 系统模式检查
        if state["mode"] != "READY":
            return False,"系统状态还为准备就绪"

        # 电机使能检查
        if not runtime.is_all_enabled():
            return False,"电机未使能"
        
        return True,"workable OK"

    # 运行电机动作组[多动作互斥]
    def run_task(self, task_name, repeat=1,task_context=None):
        OK, msg = self.check_workable()
        if not OK:
            return False, msg

        # 获取整个冰柜动作组需要占用的资源
        resources = get_task_resources(task_name)

        # 每次任务生成唯一 ID
        task_id = f"task:ice:{uuid.uuid4().hex}"

        # 申请整个任务的资源
        success = self.resource_manager.acquire_resources(
            task_id,
            "task",
            resources
        )

        if not success:
            return False, "冰柜电机资源被占用，任务无法启动"

        try:
            steps = self.system["icestepbuilder"].build(task_name)

            print("printing.....steps>>>>>>>>>>>>>>>>>>>>>>")
            print(steps)

            # 提交任务，repeat 整体执行期间持续占用资源
            self.system["ice"].submit_task(task_id, steps, repeat,task_context)

            return True, "submit task OK"

        except Exception as e:
            self.resource_manager.release_resources(task_id)
            print(f"冰柜任务提交失败：{e}")
            return False, f"冰柜任务提交失败：{e}"


    # 运行电机动作组[动作]
    def run_task_bystep(self, task_name, index,repeat=1,task_context=None):
        OK, msg = self.check_workable()
        if not OK:
            return False, msg


        # 获取整个冰柜动作组需要占用的资源
        resources = get_task_resources_bystep(task_name,index)

        # 每次任务生成唯一 ID
        task_id = f"task:ice:{uuid.uuid4().hex}"

        # 申请整个任务的资源
        success = self.resource_manager.acquire_resources(
            task_id,
            "task",
            resources
        )
        if not success:
            return False, "冰柜电机资源被占用，任务无法启动"

        try:
            steps = self.system["icestepbuilder"].build_bystep(task_name,index)

            print("printing.....steps>>>>>>>>>>>>>>>>>>>>>>")
            print(steps)

            # 提交任务，repeat 整体执行期间持续占用资源
            self.system["ice"].submit_task(task_id, steps, repeat,task_context)

            return True, "submit task OK"

        except Exception as e:
            self.resource_manager.release_resources(task_id)
            print(f"冰柜任务提交失败：{e}")
            return False, f"冰柜任务提交失败：{e}"



    #纯命令执行非互斥
    def run_icmotor_cmd(self, motor_id, action, params):
        motor = self.system["motors"]["icemotor"][motor_id]

        return self._run_motor_action(
            motor,
            BOARDTYPE_ICE,
            motor_id,
            action,
            params
        )

    def run_icedcmotor_cmd(self, motor_id, action, params):
        motor = self.system["motors"]["icedc"][motor_id]

        return self._run_motor_action(
            motor,
            BOARDTYPE_ICE_DC,
            motor_id,
            action,
            params
        )    
    
    def _pause_action(self,motor,params):
        motor.pause()

    def _stop_action(self,motor,params):
        motor.stop()
            
    def _go_action(self,motor,params):
        motor.go(
            params["target"],
            params["speed"]
        )      

    def _resetzero_action(self,motor,params):
        motor.reset_zero()  

    def _resetzeroboth_action(self,motor,params):
        motor.reset_zero_both(params["direction"],params["speed"])

    def _handzero_action(self,motor,params):
        motor.handzero()    

    def _runlong_action(self,motor,params):  
        motor.runlong(
            params["speed"],
            params["direction"]
        ) 
    def _goinout_action(self,motor,params):
        motor.go_InOut(
            params["speed"],
            params["direction"]
        )     

    def _icedc_longon(self,motor,params):
        motor.output_on()

    def _icedc_longoff(self,motor,params):
        motor.output_off()        

    def _run_motor_action(self, motor, board_id, motor_id, action, params):
        handler = self.action_map.get(action)
        if not handler:
            return False, f"unknown action: {action}"

        # 1. 判断动作是否需要申请资源
        need_resource = action not in ("pause", "stop","runlong","goinout","icedc_longon","icedc_longoff")

        resource_id = (board_id, motor_id)
        action_id = f"action:ice:{uuid.uuid4().hex}"

        if need_resource:
            # 2. 先申请资源
            success = self.resource_manager.acquire_resources(
                action_id,
                "action",
                {resource_id}
            )

            if not success:
                return False, f"电机资源被占用：{resource_id}"

            # 3. 申请成功后，再登记 Runtime
            runtime.set_running(
                motor_id=motor_id,
                action=action,
                params=params,
                board_id=board_id,
                owner_type="action",
                task_id=action_id
            )

        # 4. 执行动作
        try:
            handler(motor, params)
            return True, "run cmd OK"

        except Exception as e:
            print(f"执行动作失败：{e}")

            if need_resource:
                runtime.clear_execution(
                    motor_id,
                    board_id=board_id
                )

                self.resource_manager.release_resources(action_id)
            return False, f"执行动作失败：{e}"
                            

