from lib.newstructure.constant import *

# 定义加热板设备 江信加热板
class Heater3MotorManager:
    def __init__(self, board_id,motors,rs485):
        self.motors = motors
        self.board_id = board_id
        self.com = rs485


    def switch(self,cmd):
        # 发送运行命令
        print(f"加热控制启动{cmd}")
        if cmd == "on":
           action = 'ON'
        else:
           action = 'OFF'   

        self.com.execute_command_async(
            action, 
            [],
            priority = PRIORITY_CONTROL
        )
      
        return True,f"提交风扇启动{cmd}成功"      

    def power(self,level):    
        if level <0 or level >100:
            print("错误，档位不符合")
            return False,"错误，档位不符合" 
        self.com.execute_command_async(
            "POWER", 
            [str(level)],
            priority = PRIORITY_CONTROL
        )
        return True,f"提交加热档位{level}成功" 


     
    def read_power(self):

        self.com.execute_command_async(
            "READ_POWER", 
            [],
            priority = PRIORITY_CONTROL
        )
        return True,f"提交读取当前功率成功" 


    def read_current(self):

        self.com.execute_command_async(
            "READ_CURRENT", 
            [],
            priority = PRIORITY_CONTROL
        )
        return True,f"提交读取当前电流成功" 

    def read_temp(self):

        self.com.execute_command_async(
            "READ_TEMP", 
            [],
            priority = PRIORITY_CONTROL
        )
        return True,f"提交读取当前温度成功"     
        
       
    def read_error(self):

        self.com.execute_command_async(
            "READ_ERROR", 
            [],
            priority = PRIORITY_CONTROL
        )
        return True,f"提交读取机内错误成功"     


    def read_output_current(self):            
        self.com.execute_command_async(
            "READ_OUTPUT_CURRENT", 
            [],
            priority = PRIORITY_CONTROL
        )
        return True,f"提交读取当前电流成功" 

    def read_frequency(self):            
        self.com.execute_command_async(
            "READ_FREQUENCY", 
            [],
            priority = PRIORITY_CONTROL
        )
        return True,f"提交读取当前电流成功"     