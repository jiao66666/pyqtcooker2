from lib.newstructure.constant import *

# 定义加热板设备 自研CANBUS加热板
class HeaterMotorManager:
    def __init__(self, board_id,motors,rs485):
        self.motors = motors
        self.board_id = board_id
        self.com = rs485


    def fan_switch(self,cmd):
        # 发送运行命令
        print(f"加热板风扇控制启动{cmd}")
        if cmd == "on":
           status = '1'
        else:
           status = '0'   
        self.com.execute_command_async(
            "FAN", 
            [status],
            priority = PRIORITY_CONTROL
        )
      
        return True,f"提交风扇启动{cmd}成功"      

    def relay_switch(self,cmd):
        print(f"加热板继电器控制启动{cmd}")
        if cmd == "on":
           status = '1'
        else:
           status = '0'   
        self.com.execute_command_async(
            "RELAY", 
            [status],
            priority = PRIORITY_CONTROL
        )
        return True,f"提交继电器启动{cmd}成功"  

    def heat(self,level):    
        if level <0 or level >19:
            print("错误，档位不符合")
            return False,"错误，档位不符合" 
        self.com.execute_command_async(
            "HEAT", 
            [str(level)],
            priority = PRIORITY_CONTROL
        )
        return True,f"提交加热档位{level}成功" 

     
 


        
       
    