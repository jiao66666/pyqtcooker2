# flaskcontrol.py
from functools import wraps
from flask import Flask, render_template, jsonify,request
from lib.newstructure.constant import *
from lib.newstructure.tools import get_codiment_speed,calculate_task_parallel_speeds,is_dev_mode,apply_action_params_override,apply_action_params_override_bymotortype,get_pot_pos,build_dc_action,getTestDCMsg,validate_board_command,get_step_from_task,calculate_parallel_speeds
import webview
import threading
from lib.newstructure.system import run_system,init_system,shutdown_system,set_system_dirty,recovery_system,shutdown_device,start_system_state,stop_system_state,set_system_state,start_scan_cycle
from lib.newstructure.system_runtime import system
from lib.newstructure.runtime import runtime
from lib.newstructure.monitor import start_memory_monitor
from lib.newstructure.basecom import RS485Communication
from lib.newstructure.web_event_handler import WebEventHandler


#  2.0版本Flask Control WEB 后端服务控制程序
app = Flask(__name__)

#  仅供测试连接存储 
test_connections = {}
#  全局window实例
window = None

bus = system["bus"]
websocket = system["websocket"]
web_event_handler = WebEventHandler(bus, websocket)
web_event_handler.register()


# 根据传入的命令行参数设置端口,方便测试和生产环境使用不同的端口
if is_dev_mode():
    print("当前环境: 开发环境，使用测试端口")
    port = 3000
else:
    print("当前环境: 生产环境，使用生产端口")
    port = 5000

#添加接口前置判断条件
def require_enabled(func):
    """
    系统必须已经使能
    """

    @wraps(func)
    def wrapper(*args, **kwargs):

        if system["state"]["mode"] != "READY":

            return jsonify({
                "status": "fail",
                "message": "错误！系统未使能，请先使能设备"
            }), 400

        return func(*args, **kwargs)

    return wrapper


# 渲染前端的 HTML 页面
@app.route('/')
def index():
    return render_template('index.html')  # Flask 会自动在 templates 目录下寻找 index.html

# API 路由
@app.route('/connect', methods=['POST'])
def connect():
    print("start Enable Power")
    if system["state"]["mode"] == "READY":
        return jsonify({"status": "success","message": "已使能，请勿重复提交!"})

    if system["state"]["mode"] == "UNCONNECTED":
        if start_scan_cycle(system):
           pass
        else:    
          return jsonify({"status": "fail","message": "板子未通电，无法启动，请检测!"})

    success1,msg1=system["stepmotorsmanager"].enable_all_motors()
    success2,msg2=system["icemotorsmanager"].enable_all_motors()
    if success1 and success2:
        print("使能成功!")
        runtime.set_all_enabled(True)
        recovery_system(system)
        start_system_state(system)
        system["websocket"].send_system_state()
        return jsonify({"status": "success","message": "使能成功!"})
    else:
        print("使能失败!")
        return jsonify({"status": "fail","message": f"请稍后再试"})
    

@app.route('/disconnect', methods=['POST'])
def disconnect():
    print("start Shutdown Power")
    success=shutdown_device(system)
    if success:
        print("关闭炒菜机成功!")
        stop_system_state(system)
        system["websocket"].send_system_state()
        return jsonify({"status": "success","message": "关闭成功!"})
    else:
        print("关闭炒菜机失败!")
        return jsonify({"status": "fail","message": f"关闭失败!"})
    


@app.route('/runtastmotor', methods=['POST'])
@require_enabled
def runtastmotor():
    print("测试加料板运行")
    data = request.get_json()
    motorid = data.get('motorid')
    overtime = data.get('overtime')
    success = False
    print("收到参数 :", motorid)
  
    success,msg =  system["cookservice"].run_tastemotor_cmd(int(motorid),"feeder_timeopen",{"overtime":int(int(overtime)*1000)})
    if success :
        print("测试加料板打开成功!")
        return jsonify({"status": "success","message": f"打开{motorid}号电机运行成功"})
    else:
        print("测试加料板打开失败!")
        return jsonify({"status": "fail","message": f"运转失败!错误:{msg}"})



@app.route('/runFeederTask', methods=['POST'])
@require_enabled
def runFeederTask():
    print("测试加料板运行")
    data = request.get_json()
    pickupvol = data.get('pickupvol')
    potid = data.get('potnum')
    codiment = data.get('codiment')
    success = False
    print("收到参数 :", pickupvol,potid,codiment)
    motorObj = CODIMENTS_MAP.get((int(potid),codiment),None)
    if not motorObj:
        print("测试加料板打开失败!")
        return jsonify({"status": "fail","message": f"无法获取motorid"})
    
    motorid = motorObj['motor_id']
    speed = get_codiment_speed(int(motorid))
    #时间计算 = 总量/ 每秒多少ml
    runtime = round(int(pickupvol) / speed,3)

    success,msg =  system["cookservice"].run_tastemotor_cmd(int(motorid),"feeder_timeopen",{"overtime":int(int(runtime)*1000)})
    if success :
        print("测试加料板打开成功!")
        return jsonify({"status": "success","message": f"打开{motorid}号电机运行成功"})
    else:
        print("测试加料板打开失败!")
        return jsonify({"status": "fail","message": f"运转失败!错误:{msg}"})

@app.route('/longTastMotor', methods=['POST'])
@require_enabled
def longTastMotor():
    print("测试加料板运行")
    data = request.get_json()
    motorid = data.get('motorid')
    status = data.get('status')
    success = False
    print("收到参数 :", motorid)
    if int(status) == 1:
       hint = "打开"
       success,msg =  system["cookservice"].run_tastemotor_cmd(int(motorid),"feeder_longon",{})
    else:
       hint = "关闭"
       success,msg =  system["cookservice"].run_tastemotor_cmd(int(motorid),"feeder_longoff",{})

    if success :
        print(f"测试加料板{hint}成功!")
        return jsonify({"status": "success","message": f"持续长运行打开{motorid}号电机{hint}成功"})
    else:
        print("测试加料板打开失败!")
        return jsonify({"status": "fail","message": f"运转失败!错误:{msg}"})



@app.route('/longTastMotor_byid', methods=['POST'])
@require_enabled
def longTastMotor_byid():
    print("测试加料板运行")
    data = request.get_json()
    potid = data.get('potid')
    codiment = data.get('codiment')
    status = data.get('status')
    success = False
    print("收到参数 :", potid,codiment,status)
    motorObj = CODIMENTS_MAP.get((int(potid),codiment),None)
    if not motorObj:
        print("测试加料板打开失败!")
        return jsonify({"status": "fail","message": f"无法获取motorid"})
   
    motorid = motorObj['motor_id']
    if int(status) == 1:
       hint = "打开"
       success,msg =  system["cookservice"].run_tastemotor_cmd(int(motorid),"feeder_longon",{})
    else:
       hint = "关闭"
       success,msg =  system["cookservice"].run_tastemotor_cmd(int(motorid),"feeder_longoff",{})

    if success :
        print(f"测试加料板{hint}成功!")
        return jsonify({"status": "success","message": f"持续长运行打开{motorid}号电机{hint}成功"})
    else:
        print("测试加料板打开失败!")
        return jsonify({"status": "fail","message": f"运转失败!错误:{msg}"})



    
@app.route('/runlong', methods=['POST'])
@require_enabled
def runlong():
    print("运行电机长运转")
    data = request.get_json()
    motorid = data.get('motorid')  
    direction = data.get('direction')  
    speed = data.get('speed')  
    success = False
    print("收到参数 :", motorid, direction,speed)
    success,msg =  system["cookservice"].run_potmotor_cmd(int(motorid),"pot_runlong",{"speed":int(speed),"direction":int(direction)})
    if success :
        print("电机长运转成功!")
        return jsonify({"status": "success","message": f"长运行成功!电机：{motorid}，方向：{direction}，速度：{speed}"})
    else:
        print("电机长运转失败!")
        return jsonify({"status": "fail","message": f"长运转失败!错误:{msg}"})
    

@app.route('/runabs', methods=['POST'])
@require_enabled
def runabs():
    print("运行电机单次运转绝对值坐标")
    data = request.get_json()
    motorid = data.get('motorid')  
    direction = data.get('direction')  
    speed = data.get('speed')  
    circles = data.get('circle') 
    success = False
    print("收到参数 :", motorid, direction,speed)

    action_param = "pot_go"
    success,msg =  system["cookservice"].run_potmotor_cmd(int(motorid),action_param,{"speed": int(speed) ,"target":float(circles)})
    currentpos = system["motors"]["stepmotor"][int(motorid)].get_current_pos()
    if success :
        print("电机单次运转成功!")
        return jsonify({"status": "success","message": f"运行电机成功!电机号：{motorid}，速度：{speed}，当前位置：{currentpos}"})
    else:
        print("电机单次运转失败!")
        return jsonify({"status": "fail","message": f"运转失败!错误:{msg}"})

@app.route('/pause', methods=['POST'])
@require_enabled
def pause():
    print("暂停电机运转")
    data = request.get_json()
    motorid = data.get('motorid') 
    success = False
    print("收到参数 :", motorid)

    success,msg =  system["cookservice"].run_potmotor_cmd(int(motorid),"pot_pause",{})
    if success :
        print("电机暂停成功!")
        return jsonify({"status": "success","message": "电机暂停成功!"})
    else:
        print("电机暂停失败!")
        return jsonify({"status": "fail","message": f"电机暂停失败!错误:{msg}"})    

@app.route('/stop', methods=['POST'])
def stop():
    print("暂停电机运转")
    data = request.get_json()
    motorid = data.get('motorid') 
    success = False
    print("收到参数 :", motorid)

    success,msg = system["cookservice"].run_potmotor_cmd(int(motorid),"pot_stop",{})
    if success :
        print("电机暂停成功!")
        return jsonify({"status": "success","message": "电机暂停成功!"})
    else:
        print("电机暂停失败!")
        return jsonify({"status": "fail","message": f"电机暂停失败!错误:{msg}"})    
    
@app.route('/stopall', methods=['POST'])
def stopall():
    print("所有电机急停")
    success1 = system["stepmotorsmanager"].stop_all_motors()
    success2 = system["stepmotorsmanager"].reset_home_all()
    success3 = system["spinmotorsmanager"].stop_all_motors()
    success4 = system["icemotorsmanager"].stop_all_motors()
    success5 = system["icemotorsmanager"].reset_home_all()
    success6 = system["feedermotorsmanager"].stop_all_motors()
    set_system_dirty(system,True)
    set_system_state(system,"EMERGENCY")
    runtime.set_all_enabled(False)
    system["potmockmotor"].stop()
    system["icemockmotor"].stop()
    system["bus"].publish(
        "ESTOP_TRIGGERED",
        {}
    )
    if success1 and success2 and success3 and success4 and success5 and success6 :
        print("测试成功!")
        return jsonify({"status": "success","message": "急停所有电机成功!"})
    else:
        print("测试失败!")
        return jsonify({"status": "fail","message": f"急停所有电机失败!{success5},{success6}"})
    

@app.route('/initall', methods=['POST'])
def initall():
    print("所有电机恢复")
    success = recovery_system(system)
    success2,msg = system["stepmotorsmanager"].enable_all_motors()
    if success and success2:
        print("测试成功!")
        runtime.set_all_enabled(True)
        return jsonify({"status": "success","message": "初始化/恢复所有电机成功!"})
    else:
        print("测试失败!")
        return jsonify({"status": "fail","message": msg})
        
@app.route('/resetmotor', methods=['POST'])
@require_enabled
def resetmotor():
    print("运行电机重置")
    data = request.get_json()
    motorid = data.get('motorid')  
    direction = data.get('direction')  
    potnum = data.get('potnum')  
    success = False
    print("收到参数 :", motorid, direction,potnum)

    if int(motorid) in [POT1_MOVE_MOTOR,POT2_MOVE_MOTOR]:
       task_param = "resetzero_h"
    else:
       task_param = "resetzero_v"   

    success,msg =  system["cookservice"].run_task(task_param,potnum)
    if success :
        print("测试复位成功!")
        return jsonify({"status": "success","message": f"复位电机任务提交成功!电机：{motorid}，方向：{direction}"})
    else:
        print("测试复位失败!")
        return jsonify({"status": "fail","message": f"复位电机任务提交失败!,电机：{motorid}，错误信息:{msg}"})

@app.route('/resetmotorpot', methods=['POST'])
@require_enabled
def resetmotorpot():
    print("运行整体复位任务")
    data = request.get_json()
    potnum = int(data.get('potnum'))  # 获取 'boardtype' 参数
    success = False
    print("收到参数 :", potnum)

    action_param = "resetzero"
    pot_param = potnum
    print("run resetmotorpot action now.........")
    success,msg = system["cookservice"].run_task(action_param,pot_param)
    if success :
        print("测试复位成功!")
        return jsonify({"status": "success","message": f"自动复位电机任务提交成功!锅号：{potnum}"})
    else:
        print("测试复位失败!")
        return jsonify({"status": "fail","message": f"自动复位电机任务提交失败!,锅号：{potnum}，错误信息:{msg}"})

@app.route('/testmultitaskabs', methods=['POST'])   #绝对位置任务测试
def testmultitaskabs():
    print("1号锅测试水平翻转任务开始")

    data = request.get_json()
    speed_level = data.get('speed_level') 
    speed_flip = data.get('speed_flip') 
    repeat = data.get('repeat')

   
    success = False
    #runtask参数：[圈数，速度，方向]
    print("**************************************1号锅测试水平翻转任务开始******************************")
    move_speed = int(speed_level)   
    flip_speed = int(speed_flip)    
    move_speed = max(90, min(move_speed, 1080))
    flip_speed = max(90, min(flip_speed, 1080))

    ####### 动态修改固定动作参数 #######
    
    apply_action_params_override_bymotortype(
        "take_fire_pour",
        {
            "h": {"speed": move_speed},
            "v": {"speed": flip_speed}
        }
    )
    
    action_param = "take_fire_pour"
    pot_param = 1
    print("simulate click....")
    success,msg = system["cookservice"].run_task(action_param,pot_param,int(repeat))
    print("**************************************1号锅测试水平翻转任务结束******************************")
    if success :
        print("测试成功!")
        return jsonify({"status": "success","message": "1号锅任务提交成功!"})
    else:
        print("测试失败!")
        return jsonify({"status": "fail","message": f"测试失败!错误：{msg}"})  

@app.route('/testmultitaskabs2', methods=['POST'])   #绝对位置任务测试
def testmultitaskabs2():
    print("2号锅测试水平翻转任务开始")
    data = request.get_json()
    speed_level = data.get('speed_level') 
    speed_flip = data.get('speed_flip') 
    repeat = data.get('repeat')
   
    success = False

    #runtask参数：[圈数，速度，方向]
    print("**************************************2号锅测试水平翻转任务开始******************************")
    move_speed = int(speed_level)   #2160  tested
    flip_speed = int(speed_flip)   #2520  tested 
    move_speed = max(90, min(move_speed, 1080))
    flip_speed = max(90, min(flip_speed, 1080))

    ####### 动态修改固定动作参数 #######
    
    apply_action_params_override_bymotortype(
        "take_fire_pour",
        {
            "h": {"speed": move_speed},
            "v": {"speed": flip_speed}
        }
    )
    

    action_param = "take_fire_pour"
    pot_param = 2
    print("simulate click....")
    success,msg = system["cookservice"].run_task(action_param,pot_param,int(repeat))
    print("**************************************2号锅测试水平翻转任务结束******************************")
    if success :
        print("测试成功!")
        return jsonify({"status": "success","message": "2号锅任务提交成功!"})
    else:
        print("测试失败!")
        return jsonify({"status": "fail","message": f"测试失败!错误：{msg}"})  

@app.route('/testdc_command', methods=['POST'])
@require_enabled
def testdc_command():
    print("-------测试DC板开始------- ")
    data = request.get_json()
    dc_speed = data.get('dc_speed') 
    dc_time = data.get('dc_time') 
    command = data.get('command')    
    pot     = data.get('pot') 
    direction = data.get('direction') 

    success = False
    print(f"recv params {dc_speed},{dc_time},{command},{pot},{direction}") 
    print("收到参数:",dc_speed,dc_time,command,pot)
    
    if pot == 1:
       motor_id = POT1_SPIN_MOTOR
    else:
       motor_id = POT2_SPIN_MOTOR
       
    action, params = build_dc_action(
        command,
        direction,
        dc_speed,
        dc_time
    )

    msg = getTestDCMsg(pot,action,direction)

    print("action:",action)
    print("params:",params)
    success, result_msg = system["cookservice"].run_dcmotor_cmd(motor_id,action,params)
    if success :
        print("测试成功!")
        return jsonify({"status": "success","message": f"{msg}测试成功!"})
    else:
        print("测试失败!")
        return jsonify({"status": "fail","message": f"{result_msg}测试失败!"})    

@app.route('/gopos', methods=['POST'])
def gopos():
    print("锅位移动")
    data = request.get_json()
    potnum = int(data.get('potnum')) 
    postype = str(data.get('postype')) 
    speed= int(data.get('speed')) 
    
    speed = max(360, min(speed, 3600))

    success = False
    pos_info = get_pot_pos(potnum,postype)
    ####### 动态修改固定动作参数 #######
    
    action_param = f"go_to_{postype}"
    apply_action_params_override_bymotortype
    (
        action_param,
        {
            "h": {"speed": speed},
            "v": {"speed": speed}
        }
    )
    
    pot_param = potnum
    success,msg = system["cookservice"].run_task(action_param,pot_param)
    
    if success :
        print("测试成功!")
        return jsonify({"status": "success","message": f"提交{potnum}号锅{pos_info['msg']}移动任务成功!"})
    else:
        print("测试失败!")
        return jsonify({"status": "fail","message": f"提交{potnum}号锅{pos_info['msg']}任务失败!错误:{msg}"})    



# API 路由
@app.route('/dynamicSpeed', methods=['POST'])
def dynamicSpeed():
    print("dynamic speed")
    data = request.get_json()
    speed = data.get('speed')
    success=system["stepmotorsmanager"].speed_all(speed)
    if success:
        print("动态修改速度成功!")
        return jsonify({"status": "success","message": "动态修改速度成功!"})
    else:
        print("动态修改速度失败!")
        return jsonify({"status": "fail","message": f"动态修改速度失败!"})



@app.route('/testdata', methods=['POST'])
@require_enabled
def testdata():
    print("数据测试")
    data = request.get_json()
    cmd = data.get('cmd')
    boardtype= data.get('boardtype')
    if boardtype not in ["stepmotor","feedermotor","spinmotor"]:
        print("测试失败!")
        return jsonify({"status": "fail","message": f"提交数据测试失败！错误主板类型:{boardtype}"})    

    if not validate_board_command(boardtype,cmd):
        print("测试失败!")
        return jsonify({"status": "fail","message": f"提交数据测试失败！命令格式错误，错误主板类型:{boardtype}"})  

    success = False
    success,msg = system["boards"][boardtype].send_directcommand(cmd)

    #模拟成功
    success = True
    if success :
        print("测试成功!")
        senddata = []
        returndata = {
            "type": "testdata",
            "msg": msg
        }
        senddata.append(returndata)
        system["websocket"].send(senddata)
        return jsonify({"status": "success","message": f"提交数据测试成功!"})
    else:
        print("测试失败!")
        return jsonify({"status": "fail","message": f"提交数据测试失败！错误:{msg}"})    



@app.route('/openCom', methods=['POST'])
def openCom():
    print("打开串口")
    data = request.get_json()
    port = data.get('port')
    baut = data.get('baut')
    boardtype = data.get("boardtype")
    boardid = BOARD_NAME_MAP[boardtype] 
    success = False
    conn = RS485Communication(
        port=port,
        baudrate=baut,
        timeout=1.0,
        board_id=boardid
    )
    success=conn.test_connect()

    #模拟成功
    if success :
        print("测试成功!")
           # 保存实例
        test_connections[boardtype] = conn

        print("========== 保存测试连接 ==========")
        print("boardtype:", boardtype)
        print("port:", conn.port)
        print("conn id:", id(conn))
        print("serial_conn id:", id(conn.serial_conn))
        print("class:", conn.__class__)
        print("================================")

        return jsonify({"status": "success","message": f"打开端口{port}成功!"})
    else:
        print("测试失败!")
        return jsonify({"status": "fail","message": f"错误，打开端口{port}失败"})    


@app.route('/closeCom', methods=['POST'])
def closeCom():
    print("关闭串口")
    data = request.get_json()
    boardtype = data.get("boardtype")
 # 获取之前保存的实例
    conn = test_connections.get(boardtype)

    if conn is None:
        return jsonify({
            "status": "fail",
            "message": f"{boardtype}没有打开的测试串口"
        })
    
    try:
        conn.disconnect()
        # 关闭成功后删除实例
        del test_connections[boardtype]

        return jsonify({
            "status": "success",
            "message": f"{boardtype}测试串口关闭成功"
        })

    except Exception as e:
        print("关闭测试串口异常:", e)
        return jsonify({
            "status": "fail",
            "message": f"关闭失败: {str(e)}"
        })


@app.route('/sendCom', methods=['POST'])
def sendCom():
    print("发送指令")
    data = request.get_json()
    boardtype = data.get("boardtype")
    command   = data.get("command")
 # 获取之前保存的实例


    conn = test_connections.get(boardtype)

    print("boardtype:", boardtype)
    print("command:", command)

    print("获取 conn:", conn)

    if conn is None:
        return jsonify({
            "status": "fail",
            "message": f"{boardtype}没有打开的测试串口"
        })

    print("conn id:", id(conn))
    print("conn.port:", conn.port)
    print("conn.connected:", conn.connected)
    print("conn.serial_conn:", conn.serial_conn)

    if conn.serial_conn:
        print("serial port:", conn.serial_conn.port)
        print("serial is_open:", conn.serial_conn.is_open)
    
    success = False

    print("AAAA：准备调用 send_directcommand")

    success,resp = conn.send_directcommand(command)

    print("BBBB：send_directcommand 返回")
    print("result:", resp)

    print("========== sendCom 结束 ==========")
    if success:
        return jsonify({
            "status": "success",
            "message": f"{boardtype}发送指令{command}成功,返回为{resp[0]}"
        })
    else:
        return jsonify({
            "status": "fail",
            "message": f"{boardtype}发送指令{command}失败"
        })



@app.route('/closeWebview', methods=['POST'])
def closeWebview():
    print("关闭窗口")
    data = request.get_json()

    result = webview.windows[0].create_confirmation_dialog(
        "关闭确认",
        "确定要关闭炒菜机控制系统吗？"
    )

    if result:
        shutdown_system(system)
        window.destroy()

        return jsonify({
            "status": "success",
            "message": f"关闭成功"
        })
    else:
        return jsonify({
            "status": "success",
            "message": f"用户取消"
        })



@app.route('/testaction', methods=['POST'])
@require_enabled
def testaction():
    print("动作测试")
    data = request.get_json()
    pot = data.get('pot')
    action= data.get('action')

    print(f"pot:{pot},action:{action}")
    success = False
    action_param = action
    pot_param = pot
    success,msg = system["cookservice"].run_task(action_param,pot_param)
    
    if success :
        print("测试成功!")
        return jsonify({"status": "success","message": f"提交数据测试成功!"})
    else:
        print("测试失败!")
        return jsonify({"status": "fail","message": f"提交数据测试失败！错误:{msg}"})    



@app.route('/resetIceMotor', methods=['POST'])
@require_enabled
def resetIceMotor():
    print("动作测试")
    data = request.get_json()
    positive = data.get('positive')
    motorid = data.get('motorid')
    speed =   data.get('speed')
    print(f"positive:{positive},motorid:{motorid}")
    success = False

    action_param ="resetboth"
    success,msg = system["iceservice"].run_icmotor_cmd(int(motorid),action_param,{"speed": int(int(speed)*90),"direction":int(positive)})
    
    if success :
        print("测试成功!")
        return jsonify({"status": "success","message": f"提交数据测试成功!"})
    else:
        print("测试失败!")
        return jsonify({"status": "fail","message": f"提交数据测试失败！错误:{msg}"})    


@app.route('/zeroIceMotor', methods=['POST'])
@require_enabled
def zeroIceMotor():
    print("动作测试")
    data = request.get_json()
    motorid = data.get('motorid')
    print(f"motorid:{motorid}")
    success = False

    motorid_val = int(motorid)
    if motorid_val == ICE_MOTOR_X:
        action_name = "ice_reset_task_x"
    elif motorid_val == ICE_MOTOR_Y:
        action_name = "ice_reset_task_y"
    elif motorid_val == ICE_MOTOR_Z:
        action_name = "ice_reset_task_z" 
    elif motorid_val == ICE_MOTOR_SPIN:
        action_name = "ice_reset_task_s" 
    elif motorid_val == ICE_MOTOR_DOOR:
        action_name = "ice_reset_task_d"
    else:
        print("测试失败!")
        return jsonify({"status": "fail","message": f"提交数据测试失败！任务类型异常"})                    
    
    success,msg = system["iceservice"].run_task(action_name,1,{"task_type":RESET_TASK_TYPE})
    
    if success :
        print("测试成功!")
        return jsonify({"status": "success","message": f"提交数据测试成功!"})
    else:
        print("测试失败!")
        return jsonify({"status": "fail","message": f"提交数据测试失败！错误:{msg}"})    


@app.route('/runlongIceMotor', methods=['POST'])
@require_enabled
def runlongIceMotor():
    print("动作测试")
    data = request.get_json()
    positive = data.get('positive')
    motorid = data.get('motorid')
    speed =   data.get('speed')
    print(f"positive:{positive},motorid:{motorid}")
    success = False

    if int(speed)<=0 or int(speed)>3600:
        print("测试失败!")
        return jsonify({"status": "fail","message": f"提交数据测试失败！错误:速度参数异常"})   

    action_param = "runlong"
    success,msg = system["iceservice"].run_icmotor_cmd(int(motorid),action_param,{"speed":int(speed),"direction":int(positive)})
    if success :
        print("测试成功!")
        return jsonify({"status": "success","message": f"提交数据测试成功!"})
    else:
        print("测试失败!")
        return jsonify({"status": "fail","message": f"提交数据测试失败！错误:{msg}"})   


@app.route('/goInOutIceMotor', methods=['POST'])
@require_enabled
def goInOutIceMotor():
    print("动作测试")
    data = request.get_json()
    directionstr = data.get('directionstr')
    motorid = data.get('motorid')
    speed =   data.get('speed')
    print(f"positive:{directionstr},motorid:{motorid}")
    success = False

    if int(speed)<=0 or int(speed)>3600:
        print("测试失败!")
        return jsonify({"status": "fail","message": f"提交数据测试失败！错误:速度参数异常"})  
     
    action_param="goinout"
    success,msg = system["iceservice"].run_icmotor_cmd(int(motorid),action_param,{"speed":int(speed),"direction":directionstr})
    
    if success :
        print("测试成功!")
        return jsonify({"status": "success","message": f"提交数据测试成功!"})
    else:
        print("测试失败!")
        return jsonify({"status": "fail","message": f"提交数据测试失败！错误:{msg}"})  


@app.route('/runIceMotor', methods=['POST'])
@require_enabled
def runIceMotor():
    print("运行电机单次运转绝对值坐标")
    data = request.get_json()
    motorid = data.get('motorid')  
    speed = data.get('speed')  
    circles = data.get('circle') 
    success = False
    target = float(circles)

    action_param="go"
    success,msg =  system["iceservice"].run_icmotor_cmd(int(motorid),action_param,{"target":target,"speed":int(speed)})
    currentpos = system["motors"]["icemotor"][int(motorid)].get_current_pos()
    if success :
        print("电机单次运转成功!")
        return jsonify({"status": "success","message": f"运行电机成功!电机号：{motorid}，速度：{speed}，当前位置：{currentpos}"})
    else:
        print("电机单次运转失败!")
        return jsonify({"status": "fail","message": f"运转失败!错误:{msg}"})


@app.route('/testIceMotorTask', methods=['POST'])
@require_enabled
def testIceMotorTask():
    print("运行冰柜电机连续动作")
    data = request.get_json()
    actionname = data.get('action')  
    success = False
    
    if actionname in ["ice_open_door","ice_close_door"]:
        print("single action do")
        if actionname == "ice_open_door":
           success,msg =  system["iceservice"].run_icmotor_cmd(ICE_MOTOR_DOOR,"reset",{})
        else:
           success,msg =  system["iceservice"].run_icmotor_cmd(ICE_MOTOR_DOOR,"go",{"target":ICE_MOTOR_DOOR_TARGET_POS,"speed":ICE_MOTOR_DOOR_TARGET_SPEED})
    
    elif actionname in ["test_ice_hello","test_ice_moveall","icemotor_repeat_cycle"]:    
        if actionname not in ACTION_PARAMS_KEYLIST:
            print("动作名异常!")
            return jsonify({"status": "fail","message": f"运转失败!错误:动作名异常"})

        apply_action_params_override_bymotortype(
            actionname,
            {
                "x": {"speed": 360},
                "y": {"speed": 180},
                "z": {"speed": 720},
                "d": {"speed": 360}
            }
        )
        success,msg =  system["iceservice"].run_task(actionname)
    else:
        print("错误动作名")    
        return jsonify({"status": "fail","message": f"运转失败!错误:{msg}"})

    
    if success :
        print("电机单次运转成功!")
        return jsonify({"status": "success","message": f"运行电机成功!"})
    else:
        print("电机单次运转失败!")
        return jsonify({"status": "fail","message": f"运转失败!错误:{msg}"})


@app.route('/test_sk_action', methods=['POST'])
@require_enabled
def test_sk_action():
    print("运行冰柜电机连续动作")
    data = request.get_json()
    actionname = data.get('action')  
    repeat = data.get('repeat')
    success = False
    
    success,msg =  system["iceservice"].run_task(actionname,int(repeat),{"task_type":TEST_TASK_TYPE})
    
    if success :
        print("电机单次运转成功!")
        return jsonify({"status": "success","message": f"运行电机成功!"})
    else:
        print("电机单次运转失败!")
        return jsonify({"status": "fail","message": f"运转失败!错误:{msg}"})



@app.route('/testIceMotorTaskRepeat', methods=['POST'])
@require_enabled
def testIceMotorTaskRepeat():
    print("运行冰柜电机连续动作")
    data = request.get_json()
    actionname = data.get('action')
    motorid = data.get('motorid')
    speed = data.get("speed")
    repeat = data.get("repeat")
    target = data.get("target")  

    speedfinal=int(speed)

    if speedfinal<=0 or speedfinal>=3600:
        print("电机单次运转失败!")
        return jsonify({"status": "fail","message": f"运转失败!错误:速度异常"}) 


    repeatfinal=int(repeat)
    actionnamefinal=f"{actionname}_{ICE_MOTORID_NAME_MAP[int(motorid)]}"
    
    if actionnamefinal not in ACTION_PARAMS_KEYLIST:
        print("动作名异常!")
        return jsonify({"status": "fail","message": f"运转失败!错误:动作名异常,当前动作名{actionnamefinal}"})

    apply_action_params_override(
        actionnamefinal,
        {
            "icemotor_resetzero": {"speed": speedfinal,"target":0},
            "icemotor_moveout":{"speed":speedfinal,"target":int(target)}
        }
    )

    success = False
    success,msg =  system["iceservice"].run_task(actionnamefinal,repeatfinal)
    if success :
        print("电机单次运转成功!")
        return jsonify({"status": "success","message": f"运行电机成功!"})
    else:
        print("电机单次运转失败!")
        return jsonify({"status": "fail","message": f"运转失败!错误:{msg}"})




@app.route('/zeroIceMotorAll', methods=['POST'])
@require_enabled
def zeroIceMotorAll():
    print("运行冰柜复位")
    data = request.get_json()
    success = False
    actionname = "ice_reset_task"
    success,msg =  system["iceservice"].run_task(actionname,1,{"task_type":RESET_TASK_TYPE})
    if success :
        print("电机单次运转成功!")
        return jsonify({"status": "success","message": f"运行电机成功!"})
    else:
        print("电机单次运转失败!")
        return jsonify({"status": "fail","message": f"运转失败!错误:{msg}"})


@app.route('/iceMotorTask', methods=['POST'])
@require_enabled
def iceMotorTask():
    print("运行冰柜任务型动作")
    data = request.get_json()
    speed_x = data.get("speed_x")
    speed_y = data.get("speed_y")
    speed_z = data.get("speed_z")
    pos = data.get("pos")
    repeat = data.get("repeat")
    taskname = data.get("taskname")

    print(f"speed x:{speed_x},speed y:{speed_y},speed_z:{speed_z}")
    done_tested_pos = ICE_TESTED_POS
    if int(pos) > done_tested_pos:
        print("位置号异常!")
        return jsonify({"status": "fail","message": f"只开放{done_tested_pos}以下任务"})


    final_cordinate = system["icestorage"].get_position(int(pos))
    print(f"going to put at x:{final_cordinate['x']},y:{final_cordinate['y']},z:{final_cordinate['z']}")
   
    actionname = taskname
    if actionname not in ACTION_PARAMS_KEYLIST:
        print("动作名异常!")
        return jsonify({"status": "fail","message": f"运转失败!错误:动作名异常"})

    if taskname == "ice_put_task":
        apply_action_params_override(
        actionname,
        {
            "icemotor_x_finalputpos": {"target":final_cordinate['x'],"speed":speed_x},
            "icemotor_y_finalputpos":{"target":final_cordinate['y'],"speed":speed_y},
            "icemotor_z_finalputpos":{"target":final_cordinate['z'],"speed":speed_z}
        }
        )
        storage_action = "put"
    elif taskname == "ice_get_task":
        apply_action_params_override(
        actionname,
        {
            "icemotor_y_getsafe_pos":{"target":final_cordinate['y'],"speed":speed_y},
            "icemotor_z_getsafe_pos":{"target":final_cordinate['z'],"speed":speed_z}
        }
        )
        storage_action = "get"
    else:
        storage_action = "unknown"    

    storage_id = int(pos)
    status = system["icestorage"].get_status(storage_id)
    if storage_action == "put":
        if status == system["icestorage"].FULL:
            print(f"{pos}号储位已满")
            return jsonify({"status": "fail","message": f"{pos}号储位已满"})
    elif storage_action == "get":   
        if status == system["icestorage"].EMPTY:
            print(f"{pos}号储位为空，无法获取")
            return jsonify({"status": "fail","message": f"{pos}号储位为空"}) 
    else:
        print(f"动作类型有误")
        return jsonify({"status": "fail","message": f"动作类型有误"})  

    success = False
    success,msg =  system["iceservice"].run_task(actionname,int(repeat),{"task_name":actionname,"task_type":NORMAL_TASK_TYPE,"storage_action":storage_action,"storage_id":storage_id})
    if success :
        print("电机单次运转成功!")
        return jsonify({"status": "success","message": f"提交冰柜任务成功!"})
    else:
        print("电机单次运转失败!")
        return jsonify({"status": "fail","message": f"运转失败!错误:{msg}"})



@app.route('/iceMotorTask_SK', methods=['POST'])
@require_enabled
def iceMotorTask_SK():
    print("运行冰柜任务型动作")
    data = request.get_json()
    taskname = data.get("taskname")
    repeat = data.get('repeat')
    pos = data.get("pos")

    actionname = taskname
    if actionname not in ACTION_PARAMS_KEYLIST:
        print("动作名异常!")
        return jsonify({"status": "fail","message": f"运转失败!错误:动作名异常"})
 
    success = False
    success,msg =  system["iceservice"].run_task(actionname,1)
    if success :
        print("电机单次运转成功!")
        return jsonify({"status": "success","message": f"提交冰柜任务成功!"})
    else:
        print("电机单次运转失败!")
        return jsonify({"status": "fail","message": f"运转失败!错误:{msg}"})


#冰柜控制面板接口
@app.route('/iceMotorControl', methods=['POST'])
@require_enabled
def iceMotorControl():
    print("运行冰柜任务型动作")
    data = request.get_json()
    pos = data.get("pos")
    taskname = data.get("taskname")

    done_tested_pos = ICE_TESTED_POS
    if int(pos) > done_tested_pos:
        print("位置号异常!")
        return jsonify({"status": "fail","message": f"只开放{done_tested_pos}以下任务"})


   
    final_cordinate = system["icestorage"].get_position(int(pos))
    print(f"going to put at x:{final_cordinate['x']},y:{final_cordinate['y']},z:{final_cordinate['z']}")
   
    actionname = taskname
    if actionname not in ACTION_PARAMS_KEYLIST:
        print("动作名异常!")
        return jsonify({"status": "fail","message": f"运转失败!错误:动作名异常"})



    if taskname == "ice_put_task":
        apply_action_params_override(
        actionname,
        {
            "icemotor_x_finalputpos": {"target":final_cordinate['x']},
            "icemotor_y_finalputpos":{"target":final_cordinate['y']},
            "icemotor_z_finalputpos":{"target":final_cordinate['z']}
        }
        )
        storage_action = "put"
    elif taskname == "ice_get_task":
        apply_action_params_override(
        actionname,
        {
            "icemotor_y_getsafe_pos":{"target":final_cordinate['y']},
            "icemotor_z_getsafe_pos":{"target":final_cordinate['z']}
        }
        )
        storage_action = "get"
    else:
        storage_action = "unknown"    

    storage_id = int(pos)
    status = system["icestorage"].get_status(storage_id)
    if storage_action == "put":
        if status == system["icestorage"].FULL:
            print(f"{pos}号储位已满")
            return jsonify({"status": "fail","message": f"{pos}号储位已满"})
    elif storage_action == "get":   
        if status == system["icestorage"].EMPTY:
            print(f"{pos}号储位为空，无法获取")
            return jsonify({"status": "fail","message": f"{pos}号储位为空"}) 
    else:
        print(f"动作类型有误")
        return jsonify({"status": "fail","message": f"动作类型有误"})  

    success = False
    success,msg =  system["iceservice"].run_task(actionname,1,{"task_name":actionname,"task_type":ICE_STORAGE_TYPE,"storage_action":storage_action,"storage_id":storage_id})
    if success :
        print("电机单次运转成功!")
        return jsonify({"status": "success","message": f"提交冰柜任务成功!"})
    else:
        print("电机单次运转失败!")
        return jsonify({"status": "fail","message": f"运转失败!错误:{msg}"})



#研磨仓储控制面板接口
@app.route('/iceMotorSKControl', methods=['POST'])
@require_enabled
def iceMotorSKControl():
    print("运行冰柜任务型动作")
    data = request.get_json()
    pos = data.get("pos")
    taskname = data.get("taskname")

    done_tested_pos = ICE_TESTED_SK_POS
    if int(pos) > done_tested_pos:
        print("位置号异常!")
        return jsonify({"status": "fail","message": f"只开放{done_tested_pos}以下任务"})


   
    final_cordinate = system["icestorage_sk"].get_position(int(pos))
    print(f"going to put at x:{final_cordinate['x']},y:{final_cordinate['y']},z:{final_cordinate['z']}")
   
    actionname = taskname
    if actionname not in ACTION_PARAMS_KEYLIST:
        print("动作名异常!")
        return jsonify({"status": "fail","message": f"运转失败!错误:动作名异常"})



    if taskname == "ice_sk_put_task":
        apply_action_params_override(
        actionname,
        {
            "icemotor_x_finalputpos": {"target":final_cordinate['x']},
            "icemotor_y_finalputpos":{"target":final_cordinate['y']},
            "icemotor_z_finalputpos":{"target":final_cordinate['z']}
        }
        )
        storage_action = "put"
    elif taskname == "ice_sk_get_task":
        apply_action_params_override(
        actionname,
        {
            "icemotor_y_getsafe_pos":{"target":final_cordinate['y']},
            "icemotor_z_getsafe_pos":{"target":final_cordinate['z']}
        }
        )
        storage_action = "get"
    else:
        storage_action = "unknown"    

    storage_id = int(pos)
    status = system["icestorage_sk"].get_status(storage_id)
    if storage_action == "put":
        if status == system["icestorage_sk"].FULL:
            print(f"{pos}号储位已满")
            return jsonify({"status": "fail","message": f"{pos}号储位已满"})
    elif storage_action == "get":   
        if status == system["icestorage_sk"].EMPTY:
            print(f"{pos}号储位为空，无法获取")
            return jsonify({"status": "fail","message": f"{pos}号储位为空"}) 
    else:
        print(f"动作类型有误")
        return jsonify({"status": "fail","message": f"动作类型有误"})  

    success = False
    success,msg =  system["iceservice"].run_task(actionname,1,{"task_name":actionname,"task_type":ICE_STORAGE_SK_TYPE,"storage_action":storage_action,"storage_id":storage_id})
    if success :
        print("电机单次运转成功!")
        return jsonify({"status": "success","message": f"提交冰柜任务成功!"})
    else:
        print("电机单次运转失败!")
        return jsonify({"status": "fail","message": f"运转失败!错误:{msg}"})



@app.route('/iceMotorTaskByStep', methods=['POST'])
@require_enabled
def iceMotorTaskByStep():
    print("运行冰柜分步动作")
    data = request.get_json()
    speed_x = data.get("speed_x")
    speed_y = data.get("speed_y")
    speed_z = data.get("speed_z")
    pos = data.get("pos")
    index = data.get("index")
    taskname = data.get("taskname")

    print(f"speed x:{speed_x},speed y:{speed_y},speed_z:{speed_z}")
    final_cordinate = system["icestorage"].get_position(int(pos))
    print(f"going to put at x:{final_cordinate['x']},y:{final_cordinate['y']},z:{final_cordinate['z']}")
   
    actionname = taskname
    if actionname not in ACTION_PARAMS_KEYLIST:
        print("动作名异常!")
        return jsonify({"status": "fail","message": f"运转失败!错误:动作名异常"})

    apply_action_params_override(
        actionname,
        {
            "icemotor_x_finalputpos": {"target":final_cordinate['x'],"speed":speed_x},
            "icemotor_y_finalputpos":{"target":final_cordinate['y'],"speed":speed_y},
            "icemotor_z_finalputpos":{"target":final_cordinate['z'],"speed":speed_z}
        }
    )

    success = False
    success,msg =  system["iceservice"].run_task_bystep(actionname,int(index),1,{"task_type":STEP_TASK_TYPE})
    if success :
        print("电机单次运转成功!")
        return jsonify({"status": "success","message": f"运行电机分步任务，序号{index}成功!"})
    else:
        print("电机单次运转失败!")
        return jsonify({"status": "fail","message": f"运转失败!错误:{msg}"})




@app.route('/pauseIceMotor', methods=['POST'])
@require_enabled
def pauseIceMotor():
    print("动作测试")
    data = request.get_json()
    motorid = data.get('motorid')
    success = False

    action_param = "pause"
    success,msg = system["iceservice"].run_icmotor_cmd(int(motorid),action_param,{})
    
    if success :
        print("测试成功!")
        return jsonify({"status": "success","message": f"提交数据测试成功!"})
    else:
        print("测试失败!")
        return jsonify({"status": "fail","message": f"提交数据测试失败！错误:{msg}"}) 


@app.route('/iceMotorParallelTest', methods=['POST'])
@require_enabled
def iceMotorParallelTest():
    print("动作测试")
    data = request.get_json()
    
    taskname = "ice_get_task"
    speeds = calculate_task_parallel_speeds(
        task_name=taskname,
        parallel_index=0,
        current_positions={
            "x": 0,
            "y": 0,
            "z": 0
        }
    )

    print("第一组并行速度：", speeds)
    speeds2 = calculate_task_parallel_speeds(
        task_name=taskname,
        parallel_index=3,
        current_positions={
            "x": ICE_X_FINALPUT_POS,
            "y": ICE_Y_FINALPUT_POS,
            "z": ICE_Z_FINALPUT_POS
        }
    )
    print("第二组并行速度：", speeds2)


    success = False
    success,msg = system["iceservice"].run_task(taskname)
    
    if success :
        print("测试成功!")
        return jsonify({"status": "success","message": f"提交数据测试成功!"})
    else:
        print("测试失败!")
        return jsonify({"status": "fail","message": f"提交数据测试失败！错误:{msg}"}) 



@app.route('/resetzeroPotmotor', methods=['POST'])
@require_enabled
def resetzeroPotmotor():
    print("动作测试")
    data = request.get_json()
    positive = data.get('positive')
    motorid = data.get('motorid')
    speed =   data.get('speed')
    print(f"positive:{positive},motorid:{motorid}")
    success = False

    action_param = 'pot_resetboth'
    success,msg = system["cookservice"].run_potmotor_cmd(int(motorid),action_param,{"direction":int(positive),'speed':int(int(speed)*90)})
    
    if success :
        print("测试成功!")
        return jsonify({"status": "success","message": f"提交数据测试成功!"})
    else:
        print("测试失败!")
        return jsonify({"status": "fail","message": f"提交数据测试失败！错误:{msg}"})  



@app.route('/handleSetZero', methods=['POST'])
@require_enabled
def handleSetZero():
    print("动作测试")
    data = request.get_json()
    motorid = data.get('motorid')
    success = False

    action_param = "handzero"
    success,msg = system["iceservice"].run_icmotor_cmd(int(motorid),action_param,{})
    
    if success :
        print("测试成功!")
        return jsonify({"status": "success","message": f"提交数据测试成功!"})
    else:
        print("测试失败!")
        return jsonify({"status": "fail","message": f"提交数据测试失败！错误:{msg}"})       




@app.route('/testIceTrack', methods=['POST'])
@require_enabled
def testIceTrack():
    print("动作测试")
    data = request.get_json()
    motorid = data.get('motorid')
    repeat = data.get('repeat')
    target = data.get('target')
    speed = data.get('speed')
    success = False

    print(f"所有参数:{motorid},{repeat},{target},{speed}")

    repeatfinal=int(repeat)
    actionnamefinal=f"test_track_{ICE_MOTORID_NAME_MAP[int(motorid)]}"

    if actionnamefinal not in ACTION_PARAMS_KEYLIST:
            print("动作名异常!")
            return jsonify({"status": "fail","message": f"运转失败!错误:动作名异常,当前动作名{actionnamefinal}"})

    apply_action_params_override(
        actionnamefinal,
        {
            "go_track_end": {"target":int(target),"speed":int(speed)},
            "go_track_start": {"target":0,"speed":int(speed)},
        }
    )
  
    success,msg =  system["iceservice"].run_task(actionnamefinal,repeatfinal,{"task_type":TEST_TASK_TYPE})
    
    if success :
        print("测试成功!")
        return jsonify({"status": "success","message": f"提交数据测试成功!"})
    else:
        print("测试失败!")
        return jsonify({"status": "fail","message": f"提交数据测试失败！错误:{msg}"})  

@app.route('/test_hotboard', methods=['POST'])
@require_enabled
def test_hotboard():
    print("动作测试")
    data = request.get_json()
    cmd = data.get('cmd')
    power = data.get('power')
    potnum = data.get('potnum')

    print(f"cmd is {cmd},power is {power},potnum is {potnum} ")

    if int(potnum)==1:
        heaterModel = system["heatermotorsmanager"]
    else:
        heaterModel = None
        print("测试失败!")
        return jsonify({"status": "fail","message": f"暂未开放2号锅"})      

    success = False
    if cmd == "on":
       success,msg = heaterModel.switch("on")
    elif cmd == "off":
       success,msg = heaterModel.switch("off")    
    elif cmd == "power":
       success,msg = heaterModel.power(int(power)) 
    elif cmd == "read_power":
       success,msg = heaterModel.read_power() 
    elif cmd == "read_current":
       success,msg = heaterModel.read_current() 
    elif cmd == "read_temp":
       success,msg = heaterModel.read_temp()   
    elif cmd == "read_error":
       success,msg = heaterModel.read_error()  
    elif cmd == "read_frequency":
       success,msg = heaterModel.read_frequency() 
    elif cmd == "read_output_current":           
       success,msg = heaterModel.read_output_current()               
    else:
       success = False
       msg = "命令格式错误"
    
    if success :
        print("测试成功!")
        return jsonify({"status": "success","message": f"提交数据测试成功!"})
    else:
        print("测试失败!")
        return jsonify({"status": "fail","message": f"提交数据测试失败！错误:{msg}"})       
    

@app.route('/test_hotboard_func', methods=['POST'])
@require_enabled
def test_hotboard_func():
    print("动作测试")
    data = request.get_json()
    cmd = data.get('cmd')
    potnum = data.get('potnum')

    if int(potnum)==1:
        if cmd == "pot_fan_on" or cmd == "pot_fan_off":
            motorid = POT1_FAN
        elif cmd == "pot_spin_on" or cmd == "pot_spin_off":
            motorid = POT1_SPIN_MOTOR
        elif cmd == "pot_smoke_on" or cmd == "pot_smoke_off":
            motorid = POT1_SUCK_SMOKE
        else:
            motorid = None
    else:
        if cmd == "pot_fan_on" or cmd == "pot_fan_off":
            motorid = None
        elif cmd == "pot_spin_on" or cmd == "pot_spin_off":
            motorid = POT2_SPIN_MOTOR
        elif cmd == "pot_smoke_on" or cmd == "pot_smoke_off":
            motorid = POT2_SUCK_SMOKE
        else:
            motorid = None  

    if motorid == None:
        print("测试失败!")
        return jsonify({"status": "fail","message": f"暂未开放此功能"})      

    success = False
    if cmd == "pot_fan_on":
       success,msg = system["motors"]["feedermotor"][motorid].output_on()
    elif cmd == "pot_fan_off":
       success,msg = system["motors"]["feedermotor"][motorid].output_off()    
    elif cmd == "pot_spin_on":
       success,msg = system["motors"]["spinmotor"][motorid].longrun(1,1000) 
    elif cmd == "pot_spin_off":
       success,msg = system["motors"]["spinmotor"][motorid].stop()          
    elif cmd == "pot_smoke_on":
       success,msg = system["motors"]["feedermotor"][motorid].output_on() 
    elif cmd == "pot_smoke_off":
       success,msg = system["motors"]["feedermotor"][motorid].output_off()                   
    else:
       success = False
       msg = "命令格式错误"
    
    if success :
        print("测试成功!")
        return jsonify({"status": "success","message": f"提交数据测试成功!"})
    else:
        print("测试失败!")
        return jsonify({"status": "fail","message": f"提交数据测试失败！错误:{msg}"})       
    


#启动flask后端服务器WEB UI
def run_flask():
    app.run(
    host='0.0.0.0',   # 监听所有地址
    port=port,
    debug=False,       # 禁用调试模式
    use_reloader=False # 禁止自动重载
)

def start_server():
    t = threading.Thread(target=run_flask)
    t.daemon = True
    t.start()

#启动webview的Windows窗口控制UI
def start_webview():
    global window  # 关键：声明使用全局变量

    url = f"http://127.0.0.1:{port}"

    screen = webview.screens[0]
    width, height = 800, 1000

    x = (screen.width - width) // 2
    y = (screen.height - height) // 2

    window = webview.create_window(
        "极傲炒菜机桌面实时控制系统",
        url,
        width=width,
        height=height,
        x=x,
        y=y,
        min_size=(width, height),
        frameless=True,
        easy_drag=False  # 禁止通过网页任意位置拖动窗口
    )

    #window.events.closing += on_windows_closing
    window.events.closed += on_windows_close
    webview.start(gui='edgechromium')

def on_windows_close():
    shutdown_system(system)


def on_windows_closing():
    result = webview.windows[0].create_confirmation_dialog(
        "关闭确认",
        "确定要关闭炒菜机控制系统吗？"
    )

    if result:
        return True

    return False    

#启动炒菜机控制系统
def start_system():
    init_system()

    t = threading.Thread(
        target=lambda: run_system(system),
        daemon=False
    )
    t.start()

if __name__ == '__main__':
    start_server()
    start_system()
    start_webview()
