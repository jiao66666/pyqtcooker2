#调试日志输出开关 True 默认输出到logs  / False 默认不输出
DEBUG_STATUS = False

#原点回弹脉冲值 2560 = 0.1圈  1圈=25600
ORGSET_REBOUNCE = 0
ORGSET_ICE_Z_REBOUNCE = 0.5
ORGSET_ICE_X_REBOUNCE = 0.1
ORGSET_ICE_Y_REBOUNCE = 0.1
ORGSET_ICE_S_REBOUNCE = 0.05
ORGSET_ICE_D_REBOUNCE = 0.1
ORGSET_HOME_THRESHOLD = 0.5

ORGSET_STEP_POT_MOVE_REBOUNCE = 0.1
ORGSET_STEP_POT_FLIP_REBOUNCE = 0.2
#执行动作的任务类型
RESET_TASK_TYPE = "reset_task"     #统一回零任务
STEP_TASK_TYPE  = "step_task"      #分步执行任务
NORMAL_TASK_TYPE = "normal_task"   #默认任务类型
TEST_TASK_TYPE = "test_sk_repeat"  #测试任务类型
ICE_STORAGE_TYPE = "ice_storage"   #冰柜仓储存取类型
ICE_STORAGE_SK_TYPE = "ice_storage_sk" #冰柜研磨存取类型
########电路板通用配置#########
BOARDTYPE_FEEDER = 11     # 加料板 
BOARDTYPE_STEP = 22       # 锅步进板
BOARDTYPE_SPIN = 33       # 旋转板

BOARDTYPE_ICE_DC  = 3        # 冰柜DC板(主要是左磁吸，右磁吸,研磨电机)
BOARDTYPE_ICE     = 4        # 冰柜步进板
BOARDTYPE_HEAT    = 1        # 加热板1 江信


POT1_FAN  = 9
POT1_SUCK_SMOKE = 16
POT2_SUCK_SMOKE = 8


BOARD_NAME_MAP={
    "stepmotor":BOARDTYPE_STEP,
    "feedmotor":BOARDTYPE_FEEDER,
    "spinmotor":BOARDTYPE_SPIN,
    "icemotor":BOARDTYPE_ICE
}

BOARDID_NAME_MAP={
    BOARDTYPE_STEP:"stepmotor",
    BOARDTYPE_ICE:"icemotor",
    BOARDTYPE_SPIN:"spinmotor",
    BOARDTYPE_FEEDER:"feedmotor"
}

# 电机类型 -> 控制板 ID
MOTOR_TYPE_BOARD_MAP = {
    "step_pot": BOARDTYPE_STEP,
    "spin_pot": BOARDTYPE_SPIN,
    "feeder_pot": BOARDTYPE_FEEDER,
    "ice_pot": BOARDTYPE_ICE,
}

########锅设置########
POT1 = 1
POT2 = 2

########锅复位回弹量######
POT_RESET_REBOUNCE = 0.5
########锅复位精确速度######
POT_V_RESET_SPEED = 180
POT_H_RESET_SPEED = 90

#######锅步进板配置######
POT_BACKUP_MOTOR=  0  # 空位
POT1_MOVE_MOTOR =  2  # 1号锅移动电机编号
POT1_FLIP_MOTOR =  1  # 1号锅翻转电机编号
POT2_MOVE_MOTOR =  4  # 2号锅移动电机编号
POT2_FLIP_MOTOR =  3  # 2号锅翻转电机编号

POT_MOTOR_LIST = [POT_BACKUP_MOTOR,POT1_MOVE_MOTOR,POT1_FLIP_MOTOR,POT2_MOVE_MOTOR,POT2_FLIP_MOTOR]

########冰柜步进配置#######

STEP_MOTORID_NAME_MAP ={
    POT_BACKUP_MOTOR:"b",
    POT1_MOVE_MOTOR:"x1",
    POT1_FLIP_MOTOR:"y1",
    POT2_MOVE_MOTOR:"x2",
    POT2_FLIP_MOTOR:"y2"  
}

# 垂直轴有两个方向 限位 ，使用neg_reset先移动到顶部，再使用reset复位到零点
ICE_STEP_ALLOWED_ACTIONS  = ["go","go_delay", "reset","neg_reset","reset_run","negreset_run"]
ICE_DC_ALLOWED_ACTIONS    = ["on", "off","off_fast"]
ICE_TESTED_POS = 4       #当前开放的测试冰柜位置
ICE_TESTED_SK_POS = 0    #当前开放的研磨测试位置


ICE_MOTOR_X = 3          #冰柜x   正转向右
ICE_MOTOR_DOOR = 1       #冰柜门  
ICE_MOTOR_Y = 2          #冰柜y   正转向左
ICE_MOTOR_Z = 0          #冰柜z   正转向右
ICE_MOTOR_SPIN = 4       #磁铁旋转器

ICE_DC_MAGL = 8     #磁吸左
ICE_DC_MAGR = 7     #磁吸右
ICE_DC_SK   = 12    #研磨电机

ICE_MOTOR_LIST = [ICE_MOTOR_X,ICE_MOTOR_DOOR,ICE_MOTOR_Y,ICE_MOTOR_Z,ICE_MOTOR_SPIN]
ICE_DC_LIST = [1,2,3,4,5,6,7,8,9,10,11,12]

ICE_MOTOR_DOOR_TARGET_SPEED = 360    #冰柜门关门转速
ICE_MOTOR_DOOR_TARGET_POS   = 3.28   #冰柜门关门绝对值坐标


#放盒相关参数
ICE_Z_OUTTRACK_POS          = 93.78  #Z轴准备碰盒子前位置 
ICE_Y_OUTTRACK_POS          = 1.04   #Y轴准备取盒位置 
ICE_X_OUTTRACK_POS          = 2.20   #X轴准备碰盒子前位置 

ICE_X_TOUCH_POS             = 2.33   #X轴碰盒子最终位置 
ICE_X_SAFE_POS              = 9.5    #X轴送完盒子回退一点方便Z升降
ICE_Z_SAFE_POS              = 10.0   #Z轴安全轨道
ICE_Z_FLY_TRACK             = 60     #Z轴取完盒子腾空

ICE_Y_SAFEZERO              = 0.15   #Y轴回零前安全位置
ICE_Z_SAFEZERO              = 2.0   #Z轴回零前安全位置 
ICE_Z_SAFE_TRIGGER          = 3.0   #Z轴同步安全位
ICE_X_SAFEZERO              = 1.0   #X轴回零前安全位置    

ICE_Z_FINALPUT_POS          = 4.27  #Z轴最终放盒位置 
ICE_Y_FINALPUT_POS          = 0.2   #Y轴最终放盒位置 
ICE_X_FINALPUT_POS          = 12.0  #X轴最终放盒位置 

MAX_Z_SPEED                 = 6000  #Z轴运动最大速度 
ICE_Y_OUTSPEED              = 66    #Y轴出去取盒多轴同步速度 
ICE_X_OUTSPEED              = 138   #X轴出去取盒多轴同步速度
ICE_Y_PUTSPEED              = 87    #Y轴去放盒多轴同步速度
ICE_X_PUTSPEED              = 700   #X轴出去取盒多轴同步速度


#取盒相关参数
ICE_X_GET_SAFEPOS           = 11.87  #X轴取盒安全位
ICE_Y_GET_SAFEPOS           = 0.2    #Y轴取盒安全位
ICE_Z_GET_SAFEPOS           = 4.27   #Z轴取盒安全位 
ICE_X_GET_TOUCH             = 12.0   #X轴最终触碰盒子位

ICE_X_GET_SPEED             = 1000   #X轴出去速度
ICE_Y_GET_SPPED             = 360    #Y轴出去速度
ICE_Z_GET_SPEED             = 3600   #Z轴出去速度

ICE_X_THROW_POS             = 7.10   #X轴扔盒位置 
ICE_Y_THROW_POS             = 1.29   #Y轴扔盒位置 
ICE_Z_THROW_POS             = 100.66 #Z轴扔盒位置 
ICE_SPIN_ROTATE_TARGET      = 0.5    #旋转轴180度目标位
ICE_SPIN_SPEED              = 30     #旋转轴速度 

ICE_X_THROW_SPEED           = 305    #X轴扔盒同步速度
ICE_Y_THROW_SPEED           = 68     #Y轴扔盒同步速度


ICE_X_STAY_POS              = 2.33  #X轴空盒放置位
ICE_Y_STAY_POS              = 1.04  #Y轴空盒放置位
ICE_Z_STAY_POS              = 60    #Z轴空盒放置位
ICE_Z_TRIGGER_POS           = 65    #XY可同步动的触发位
ICE_Z_SAFE_READY_PUT        = 85    #Z最终放盒前提前位
ICE_Z_FINAL_PUT             = 90    #Z轴最终松盒位
ICE_X_TRIGGER_POS           = 2.15  #X轴安全回零前位置


ICE_SK_POS1_X               = 2.77  #研磨1号位x轴悬空位
ICE_SK_POS1_Y               = 2.81  #研磨1号位y轴悬空位
ICE_SK_POS1_Z               = 73.34 #研磨1号位z轴悬空位
ICE_SK_POS1_Z_READY         = 90    #研磨1号位z轴准备取盒
ICE_SK_POS1_Z_FINAL         = 97.16 #研磨1号位z轴最终取盒
ICE_SK_POS1_Z_SAFE          = 80
ICE_SK_POS1_SHAKE_X         = 7.10
ICE_SK_POS1_SHAKE_Y         = 1.29
ICE_SK_POS1_SHAKE_Z         = 75

# 冰柜相关映射
ICE_MOTORID_NAME_MAP ={
    ICE_MOTOR_X:"x",
    ICE_MOTOR_Y:"y",
    ICE_MOTOR_Z:"z",
    ICE_MOTOR_DOOR:"d",
    ICE_MOTOR_SPIN:"s"    
}

#冰柜仓储
ICE_STORAGE_MAP = {
    1:  {"x": 12, "y": 0.20, "z": 4.27},
    2:  {"x": 12, "y": 2.14, "z": 3.6},
    3:  {"x": 12, "y": 0.20, "z": 22.88},
    4:  {"x": 12, "y": 2.14, "z": 22.20},
    5:  {"x": 0, "y": 0, "z": 0},
    6:  {"x": 0, "y": 0, "z": 0},
    7:  {"x": 0, "y": 0, "z": 0},
    8:  {"x": 0, "y": 0, "z": 0},
    9:  {"x": 0, "y": 0, "z": 0},
    10: {"x": 0, "y": 0, "z": 0},
    11: {"x": 0, "y": 0, "z": 0},
    12: {"x": 0, "y": 0, "z": 0},
    13: {"x": 0, "y": 0, "z": 0},
    14: {"x": 0, "y": 0, "z": 0},
    15: {"x": 0, "y": 0, "z": 0},
    16: {"x": 0, "y": 0, "z": 0},
    17: {"x": 0, "y": 0, "z": 0},
    18: {"x": 0, "y": 0, "z": 0},
    19: {"x": 0, "y": 0, "z": 0},
    20: {"x": 0, "y": 0, "z": 0},
    21: {"x": 0, "y": 0, "z": 0},
    22: {"x": 0, "y": 0, "z": 0},
    23: {"x": 0, "y": 0, "z": 0},
    24: {"x": 0, "y": 0, "z": 0},
}

#研磨仓储
ICE_STORAGE_MAP_SK = {
    1:  {"x": 0, "y": 0, "z": 0},
    2:  {"x": 0, "y": 0, "z": 0},
    3:  {"x": 0, "y": 0, "z": 0},
    4:  {"x": 0, "y": 0, "z": 0}
}

#########锅位置配置############
POT1_POS_OUTFOOD_FLIP  = 10  # 1号锅外倒菜位,翻转位
POT1_POS_OUTFOOD_LEVEL = 4.17  # 1号锅外倒菜位，水平位
POT1_POS_INFOOD_FLIP  = 4.5  # 1号锅内倒菜位,翻转位
POT1_POS_INFOOD_LEVEL = 4.17  # 1号锅内倒菜位，水平位     updated 2026.12.3
POT1_POS_WASHPOT_FLIP  = -11.05  # 1号锅洗锅位,翻转位      updated 2026.12.3
POT1_POS_WASHPOT_LEVEL = 4.17  # 1号锅洗锅位，水平位
POT1_POS_FIREPOT_FLIP  = 0  # 1号锅烧菜位,翻转位
POT1_POS_FIREPOT_LEVEL = 0  # 1号锅烧菜位，水平位
POT1_POS_DROPFOOD_FLIP  = 20 # 号锅最终倒菜位置
POT_POS_SAFE_FLIP1 = 4.5  # 锅移动安全位,翻转位

POT2_POS_OUTFOOD_FLIP  = 10  # 2号锅外倒菜位,翻转位
POT2_POS_OUTFOOD_LEVEL = 3.9  # 2号锅外倒菜位，水平位
POT2_POS_INFOOD_FLIP  = 5.0  # 2号锅内倒菜位,翻转位
POT2_POS_INFOOD_LEVEL = 3.9  # 2号锅内倒菜位，水平位
POT2_POS_WASHPOT_FLIP  = -10  # 2号锅洗锅位,翻转位
POT2_POS_WASHPOT_LEVEL = 3.9  # 2号锅洗锅位，水平位
POT2_POS_FIREPOT_FLIP  = 0  # 2号锅烧菜位,翻转位
POT2_POS_FIREPOT_LEVEL = 0  # 2号锅烧菜位，水平位
POT2_POS_DROPFOOD_FLIP  = 20 # 号锅最终倒菜位置
POT_POS_SAFE_FLIP2 = 5.0  # 锅移动安全位,翻转位


#######加料板配置###########

FLAVORMOTOR1 = 1
FLAVORMOTOR2 = 2
FLAVORMOTOR3 = 3
FLAVORMOTOR4 = 4
FLAVORMOTOR5 = 5
FLAVORMOTOR6 = 6
FLAVORMOTOR7 = 7   
FLAVORMOTOR8 = 8   

FLAVORMOTOR9 = 9   
FLAVORMOTOR10 = 10 
FLAVORMOTOR11 = 11
FLAVORMOTOR12 = 12
FLAVORMOTOR13 = 13
FLAVORMOTOR14 = 14
FLAVORMOTOR15 = 15
FLAVORMOTOR16 = 16



FEED_MOTOR_LIST = [
    FLAVORMOTOR1,
    FLAVORMOTOR2,
    FLAVORMOTOR3,
    FLAVORMOTOR4,
    FLAVORMOTOR5,
    FLAVORMOTOR6,
    FLAVORMOTOR7,  
    FLAVORMOTOR8,  
    FLAVORMOTOR9,  
    FLAVORMOTOR10,
    FLAVORMOTOR11,
    FLAVORMOTOR12,
    FLAVORMOTOR13,
    FLAVORMOTOR14,
    FLAVORMOTOR15,
    FLAVORMOTOR16
]

POT1_FLAVOR_LIST = [FLAVORMOTOR1,FLAVORMOTOR2,FLAVORMOTOR4,FLAVORMOTOR15]

# 蠕动泵与加料瓶映射
# speed: 流速 ml/s
# key = (锅号,料瓶)
CODIMENTS_MAP = {
    (1, 'water'): {
        'motor_id': FLAVORMOTOR1,
        'speed': 1.492,
    },
    (1, 'oil'): {
        'motor_id': FLAVORMOTOR2,
        'speed': 0.321,
    },
    (1, 'soy'): {
        'motor_id': FLAVORMOTOR4,
        'speed': 1,
    },
    (1, 'wine'): {
        'motor_id': FLAVORMOTOR15,
        'speed': 1,
    },
    (2, 'water'): {
        'motor_id': FLAVORMOTOR10,
        'speed': 2.129,
    },
    (2, 'oil'): {
        'motor_id': FLAVORMOTOR11,
        'speed': 0.367,
    },
    (2, 'soy'): {
        'motor_id': FLAVORMOTOR6,
        'speed': 1,
    },
    (2, 'wine'): {
        'motor_id': FLAVORMOTOR13,
        'speed': 1,
    }
}

########DC旋转板配置######
POT1_SPIN_MOTOR = 0  # 1号锅旋转DC电机编号
POT2_SPIN_MOTOR = 1  # 2号锅旋转DC电机编号

SPIN_MOTOR_LIST = [POT1_SPIN_MOTOR,POT2_SPIN_MOTOR]


########其它配置###########

RESET_PULSES = 3200000 #复位给的脉冲数
MICRO_STEP = 128  #当前步进电机细分
FB_CHECK_INTERVAL = 0.05        #坐标反馈检查间隔  #0.1 isOK
MTSTATUS_CHECK_INTERVAL = 0.05  #电机状态检查间隔  #0.2 isOK
ADJUSTSPEED_INTERVAL = 0.05      #动态调速间隔
ACC_BOUND = 0.4  #曲线运动加速度开始位置百分比
DEC_BOUND = 0.8  #减速运动减速开始位置百分比

FLIP_EXITPOS = 1.0  #翻转同步退出位置
MOVE_EXITPOS = 2.8  #移动同步退出位置
FLIP_EXITPOS2 = 4.0 #洗锅翻转退出位置



#动作组->子动作参数Key 映射  
#【参数说明】 
# [0]:"h":水平步进电机，"v":垂直步进电机, "s":旋转DC电机 ，"f":加料电机 ,"x":冰柜x电机,"y":冰柜y电机,"z":冰柜z电机,"d":冰柜门电机
# [1]:动作名，关联参数表映射 
# [2]:"go","reset"关联具体电机动作 
# [3]:阻塞时的动作
# 关于回零动作备注: 同时考虑当前位置 在零位情况与 快速回零，慢速回零，使用run和run_optional替换依赖于target的go更健全。（如果限位能正常读取则不必走run_optional这一步)
ACTION_PARAMS_KEYLIST = {
    "takefood_fire": [
        ("v", "flip_out_togetfood","go"),
        ("h", "move_out_togetfood","go", [
            ("h", "move_to_wait","go"),
            ("h", "move_to_track","go"),
        ]),
        ("h", "move_in_tofirefood","go"),
        ("v", "flip_in_tofirefood","go"),
    ],
    "resetzero":[ 
       ("h","potmotor_reset_rebounce","reset_run"),
       ("h","potmotor_reset_move","reset"),
       ("h","potmotor_reset_rebounce","reset_run"),
       ("h","potmotor_reset_move_finally","reset"),
       ("v","potmotor_reset_rebounce","reset_run"),
       ("v","potmotor_reset_flip","reset"),
       ("v","potmotor_reset_rebounce","reset_run"),
       ("v","potmotor_reset_flip_finally","reset")
    ],
    "resetzero_h":[
       ("h","potmotor_reset_rebounce","reset_run"),
       ("h","potmotor_reset_move","reset"),
       ("h","potmotor_reset_rebounce","reset_run"),
       ("h","potmotor_reset_move_finally","reset"),
    ],
    "resetzero_v":[
       ("v","potmotor_reset_rebounce","reset_run"),
       ("v","potmotor_reset_flip","reset"),
       ("v","potmotor_reset_rebounce","reset_run"),
       ("v","potmotor_reset_flip_finally","reset")
    ],
    "take_fire_pour":[
        ("h", "move_in_tofirefood","go"),
        ("v", "flip_in_tofirefood","go"),
        ("v", "flip_out_togetfood","go"),
        ("h", "move_out_togetfood","go", [
            ("h", "move_to_wait","go"),
            ("h", "move_to_track","go"),
        ]),
        ("h", "move_in_tofirefood","go"),
        ("v", "flip_in_tofirefood","go"),
        ("v", "flip_out_togetfood","go"),
        ("h", "move_out_togetfood","go", [
            ("h", "move_to_wait","go"),
            ("h", "move_to_track","go"),
        ]),
        ("v", "flip_out_pour","go"),
        ("v", "flip_in_wash","go"),
        ("v", "flip_out_getfood","go"),
        ("h", "move_in_tofirefood","go"),
        ("v", "flip_in_tofirefood","go")
    ],
    "go_to_pos_outfood":[
        ("v","flip_to_safepos","go"),
        ("h","move_out_togetfood","go", [
            ("h", "move_to_wait","go"),
            ("h", "move_to_track","go"),
        ]),
        ("v","flip_to_outfood","go")
    ],
    "go_to_pos_infood":[
        ("v","flip_to_safepos","go"),
        ("h","move_out_togetfood","go", [
            ("h", "move_to_wait","go"),
            ("h", "move_to_track","go"),
        ]),
        ("v","flip_to_infood","go")
    ],
    "go_to_pos_washpot":[
        ("v","flip_to_safepos","go"),
        ("h","move_out_togetfood","go", [
            ("h", "move_to_wait","go"),
            ("h", "move_to_track","go"),
        ]),
        ("v","flip_to_washpot","go")
    ],
    "go_to_pos_firepot":[
        ("v","flip_to_safepos","go"),
        ("h","move_in_tofirefood","go", [
            ("h", "move_to_wait","go"),
            ("h", "move_to_track","go"),
        ]),
        ("v","flip_in_firepot","go")
    ],
    "test_movemove":[
        ("h","move_out","go"),
        ("h","move_zero","go")
    ],
    "test_moveflip":[
        ("v","flip_out","go"),
        ("h","move_out","go")
    ],
    "test_moveflip_reset":[
        ("h","move_zero","go"),
        ("v","flip_zero","go")
    ],
    "test_all":[
        ("v","flip_out","go"),
        ("h","move_out","go"),
        ("h","move_zero","go"),
        ("v","flip_zero","go"),
        ("v","flip_out","go"),
        ("h","move_out","go"),
        ("v","flip_pour","go"),
        ("v","flip_wash","go"),
        ("v","flip_out","go"),
        ("h","move_zero","go"),
        ("v","flip_zero","go")
    ],
    "test_move_spin":[
        ("h","move_out","go"),
        ("s","spin_for_wash","go"),
        ("h","move_zero","go")
    ],
    "test_ice_moveall":[
        ("x","reset_zero","reset"),
        ("y","reset_zero","reset"),
        ("z","reset_zero_fast","reset"),
        ("d","reset_zero","reset"),
        ("x","move_for_test_x","go"),
        ("y","move_for_test_y","go"),
        ("z","move_for_test_z","go"),
        ("d","move_for_test_door","go")
    ],
    "test_ice_hello":[
        ("x","reset_zero","reset"),
        ("z","reset_zero_fast","reset")
    ],
    "icemotor_repeat_cycle_x":[
        ("x","icemotor_resetzero","reset"),
        ("x","icemotor_moveout","go"),
        ("x","icemotor_resetzero","reset")
    ],
    "icemotor_repeat_cycle_y":[
        ("y","icemotor_resetzero","reset"),
        ("y","icemotor_moveout","go"),
        ("y","icemotor_resetzero","reset")
    ],
    "icemotor_repeat_cycle_z":[
        ("z","icemotor_resetzero","reset"),
        ("z","icemotor_moveout","go"),
        ("z","icemotor_resetzero","reset")
    ],
    "icemotor_repeat_cycle_d":[
        ("d","icemotor_resetzero","reset"),
        ("d","icemotor_moveout","go"),
        ("d","icemotor_resetzero","reset")
    ],
    "test_track_x":[
        ("x","go_track_end","go"),
        ("x","go_track_start","go")
    ],
    "test_track_y":[
        ("y","go_track_end","go"),
        ("y","go_track_start","go")
    ],
    "test_track_z":[
        ("z","go_track_end","go"),
        ("z","go_track_start","go")
    ],
    "test_track_d":[
        ("d","go_track_end","go"),
        ("d","go_track_start","go")
    ],
    "test_track_s":[
        ("s","go_track_end","go"),
        ("s","go_track_start","go")
    ],
    "ice_reset_task":[
        ("z","icemotor_resetzero_fast","neg_reset"),
        ("z","icemotor_z_rebounce","negreset_run"),
        ("z","icemotor_resetzero_finally","neg_reset"),

        ("x","icemotor_x_rebounce","reset_run"),
        ("x","icemotor_resetzero","reset"),
        ("x","icemotor_x_rebounce","reset_run"),
        ("x","icemotor_resetzero_finally","reset"),

        
        ("z","icemotor_resetzero_fast","reset"),
        ("z","icemotor_z_rebounce","reset_run"),
        ("z","icemotor_resetzero_finally","reset"),

        ("y","icemotor_y_rebounce","reset_run"),
        ("y","icemotor_resetzero","reset"),
        ("y","icemotor_y_rebounce","reset_run"),
        ("y","icemotor_resetzero_finally","reset"),
       
        ("s","icemotor_s_rebounce","go"),
        ("s","icemotor_s_gozero","go")
    ],
    "ice_reset_task_x":[
        ("x","icemotor_x_rebounce","reset_run"),
        ("x","icemotor_resetzero","reset"),
        ("x","icemotor_x_rebounce","reset_run"),
        ("x","icemotor_resetzero_finally","reset")
    ],
    "ice_reset_task_y":[
        ("y","icemotor_y_rebounce","reset_run"),
        ("y","icemotor_resetzero","reset"),
        ("y","icemotor_y_rebounce","reset_run"),
        ("y","icemotor_resetzero_finally","reset")
    ],
    "ice_reset_task_z":[
        ("z","icemotor_z_rebounce","reset_run"),
        ("z","icemotor_resetzero","reset"),
        ("z","icemotor_z_rebounce","reset_run"),
        ("z","icemotor_resetzero_finally","reset")
    ],
    "ice_reset_task_s":[
        ("s","icemotor_s_rebounce","go"),
        ("s","icemotor_s_gozero","go")
    ],
    "ice_reset_task_d":[
        ("d","icemotor_d_rebounce","reset_run"),
        ("d","icemotor_resetzero","reset"),
        ("d","icemotor_d_rebounce","reset_run"),
        ("d","icemotor_resetzero_finally","reset")
    ],
    "ice_put_task":[
        ("parallel",[
            ("z","icemotor_z_outtrack","go"),
            ("y","icemotor_y_outtrack","go"),
            ("x","icemotor_x_outtrack","go")
        ]),
        ("x","icemotor_x_touch","go"),
        ("ml","icemotor_ml_suck","on"),
        ("parallel",[
            ("x","icemotor_x_finalputpos","go"),
            ("z","icemotor_z_finalputpos","go"),
            ("y","icemotor_y_finalputpos","go")
        ],{
        "start_mode": "position",
        "triggers": [
            ("z", ICE_Z_FLY_TRACK, "x",-1),
            ("z", ICE_Z_FLY_TRACK, "y",-1)
        ]
        }),
        ("ml","icemotor_ml_suck","off"),
        ("parallel",[
            ("z","icemotor_z_safezero","go"),
            ("y","icemotor_y_safezero","go"),
            ("x","icemotor_x_safezero","go")
        ],{
        "start_mode": "position",
        "triggers": [
            ("z", ICE_Z_SAFE_TRIGGER, "x",-1),
            ("z", ICE_Z_SAFE_TRIGGER, "y",-1)
        ]
        }),
        ("parallel",[
            ("x","icemotor_resetzero","reset"),
            ("y","icemotor_resetzero","reset"),
            ("z","icemotor_resetzero","reset")
        ])
    ],
    "ice_get_task":[
        ("parallel",[
            ("x","icemotor_x_getsafe_pos","go"),
            ("y","icemotor_y_getsafe_pos","go"),
            ("z","icemotor_z_getsafe_pos","go")
        ]),
        ("x","icemotor_x_get_touch","go"),
        ("ml","icemotor_ml_suck","on"),
        ("parallel",[
            ("x","icemotor_x_throwsafe_pos","go"),
            ("y","icemotor_y_throwsafe_pos","go"),
            ("z","icemotor_z_throwsafe_pos","go"),
        ],{
        "start_mode": "position",
        "triggers": [
            ("x", ICE_X_SAFE_POS, "y",-1),
            ("x", ICE_X_SAFE_POS, "z",-1)
        ]
        }),
        ("s","icemotor_s_rotate","go_delay"),
        ("s","icemotor_s_gozero","go"),
        ("parallel",[
            ("x","icemotor_x_putsafe_pos","go"),
            ("y","icemotor_y_putsafe_pos","go"),
            ("z","icemotor_z_putsafe_pos","go"),
        ],{
        "start_mode": "position",
        "triggers": [
            ("z", ICE_Z_TRIGGER_POS, "x",-1),
            ("z", ICE_Z_TRIGGER_POS, "y",-1)
        ]
        }),
        ("z","icemotor_z_readyput_pos","go"),
        ("z","icemotor_z_finalput_pos","go"),
        ("ml","icemotor_ml_suck","off"),
        ("parallel",[
            ("z","icemotor_z_safezero","go"),
            ("y","icemotor_y_safezero","go"),
            ("x","icemotor_x_safezero","go")
        ],{
        "start_mode": "position",
        "triggers": [
            ("x", ICE_X_TRIGGER_POS, "y",-1),
            ("x", ICE_X_TRIGGER_POS, "z",-1)
        ]
        }),
        ("parallel",[
            ("x","icemotor_resetzero","reset"),
            ("y","icemotor_resetzero","reset"),
            ("z","icemotor_resetzero","reset")
        ])
    ],
    "test_sk_gopos":[
        ("x","icemotor_sk_x","go"),
        ("y","icemotor_sk_y","go"),
        ("z","icemotor_sk_z","go")
    ],
    "test_sk_repeat":[
        ("z","icemotor_sk_z_ready","go"),
        ("z","icemotor_sk_z_final","go"),
        ("z","icemotor_sk_z","go"),
        ("sk","icemotor_sk_do","on"),
        ("sk","icemotor_sk_do","off_fast"),
        ("z","icemotor_sk_z_ready","go"),
        ("z","icemotor_sk_z_final","go"),
        ("z","icemotor_sk_z","go")
    ],
    "ice_sk_task":[
        ("parallel",[
            ("x","icemotor_sk_x","go"),
            ("y","icemotor_sk_y","go"),
            ("z","icemotor_sk_z","go")
        ]),
        ("z","icemotor_sk_z_ready","go"),
        ("z","icemotor_sk_z_final","go"),
        ("parallel",[
            ("x","icemotor_x_sksafe_pos","go"),
            ("y","icemotor_y_sksafe_pos","go"),
            ("z","icemotor_z_sksafe_pos","go"),
        ],{
        "start_mode": "position",
        "triggers": [
            ("z", ICE_SK_POS1_Z_SAFE, "x",-1),
            ("z", ICE_SK_POS1_Z_SAFE, "y",-1)
        ]
        }),
        ("sk","icemotor_sk_do","on"),
        ("sk","icemotor_sk_do","off_fast"),
        ("parallel",[
            ("x","icemotor_sk_x","go"),
            ("y","icemotor_sk_y","go"),
            ("z","icemotor_sk_z","go"),
        ],{
        "start_mode": "position",
        "triggers": [
            ("z", ICE_SK_POS1_Z_SAFE, "x",-1),
            ("z", ICE_SK_POS1_Z_SAFE, "y",-1)
        ]
        }),
        ("z","icemotor_sk_z_ready","go"),
        ("z","icemotor_sk_z_final","go"),
        ("parallel",[
            ("z","icemotor_z_safezero","go"),
            ("y","icemotor_y_safezero","go"),
            ("x","icemotor_x_safezero","go")
        ],{
        "start_mode": "position",
        "triggers": [
            ("z", ICE_SK_POS1_Z_SAFE, "x",-1),
            ("z", ICE_SK_POS1_Z_SAFE, "y",-1)
        ]
        }),
        ("parallel",[
            ("x","icemotor_resetzero","reset"),
            ("y","icemotor_resetzero","reset"),
            ("z","icemotor_resetzero","reset")
        ])
    ],
    "ice_sk_put_task":[

    ],
    "ice_sk_get_task":[
        
    ]
}


#连续自动动作参数配置
BASE_SPEED = 360  
POT1_VSAFE_POS = 4.5
POT2_VSAFE_POS = 5.0
POT1_HSAFE_POS = 4.17
POT2_HSAFE_POS = 3.9
POT1_WAIT_POS  = 1.5
POT2_WAIT_POS  = 1
POT_POUR_POS   = 20
POT_WASH_POS   = -11.05
POT_RESET_POS  = 0
POT_INTAKE_POS   = 10

#子动作参数KEY->命令参数 映射
#pot_params决定1，2锅具体参数的覆盖
ACTION_PARAMS_CONFIG = {
    "flip_out_togetfood": {
        "speed": BASE_SPEED,
        "target": POT_RESET_POS,
        "pot_params": {
            1: {
                "target": POT1_VSAFE_POS
            },
            2: {
                "target": POT2_VSAFE_POS
            }
        }
    },
    "move_out_togetfood": {
        "speed": BASE_SPEED,
        "target":POT_RESET_POS,
        "pot_params": {
            1: {
                "target": POT1_HSAFE_POS
            },
            2: {
                "target": POT2_HSAFE_POS
            }
        }
    },
    "move_to_wait": {
        "speed": BASE_SPEED,
        "target":POT_RESET_POS,
        "pot_params": {
            1: {
                "target": POT1_WAIT_POS
            },
            2: {
                "target": POT2_WAIT_POS
            }
        }
    },
    "move_to_track": {
        "speed": BASE_SPEED,
        "target":POT_RESET_POS,
        "pot_params": {
            1: {
                "target": POT1_HSAFE_POS
            },
            2: {
                "target": POT2_HSAFE_POS
            }
        }
    },
    "move_in_tofirefood": {
        "speed": BASE_SPEED,
        "target":POT_RESET_POS,
    },
    "flip_in_tofirefood": {
        "speed": BASE_SPEED,
        "target":POT_RESET_POS,
    },
    "flip_out_pour": {
        "speed": BASE_SPEED,
        "target":POT_POUR_POS,
    },
    "flip_in_wash": {
        "speed": BASE_SPEED,
        "target":POT_WASH_POS,
    },
    "flip_out_getfood": {
        "speed": BASE_SPEED,
        "target":POT_RESET_POS,
        "pot_params": {
            1: {
                "target": POT1_VSAFE_POS
            },
            2: {
                "target": POT2_VSAFE_POS
            }
        }
    },
    "flip_to_safepos":{
        "speed": BASE_SPEED,
        "target":POT_RESET_POS,
        "pot_params": {
            1: {
                "target": POT1_VSAFE_POS
            },
            2: {
                "target": POT2_VSAFE_POS
            }
        }
    },

    "flip_to_outfood":{
        "speed": BASE_SPEED,
        "target":POT_POUR_POS,
    },
    "flip_to_infood":{
        "speed": BASE_SPEED,
        "target":POT_INTAKE_POS,
    },
    "flip_to_washpot":{
        "speed": BASE_SPEED,
        "target":POT_WASH_POS,
    },
    "flip_in_firepot":{
        "speed": BASE_SPEED,
        "target":POT_RESET_POS,
    },
    "move_out":{
        "speed": BASE_SPEED,
        "target":POT_RESET_POS,
        "pot_params": {
            1: {
                "target": POT1_HSAFE_POS
            },
            2: {
                "target": POT2_HSAFE_POS
            }
        }
    },
    "move_zero":{
        "speed": BASE_SPEED,
        "target":POT_RESET_POS,
    },
    "flip_out":{
        "speed": BASE_SPEED,
        "target":POT_RESET_POS,
        "pot_params": {
            1: {
                "target": POT1_VSAFE_POS
            },
            2: {
                "target": POT2_VSAFE_POS
            }
        }
    },
    "flip_zero":{
        "speed": BASE_SPEED,
        "target":POT_RESET_POS,
    },
    "flip_pour":{
        "speed": BASE_SPEED,
        "target":POT_POUR_POS,
    },
    "flip_wash":{
        "speed": BASE_SPEED,
        "target":POT_WASH_POS,
    },
    "spin_for_wash":{
        "duration": 10000,
        "speed": 1000,
        "direction":1
    },
    "spin_for_fire":{
        "duration":100000,
        "speed": 500,
        "direction":-1
    },
    "reset_zero":{
        "speed":90
    },
    "reset_zero_fast":{
        "speed":360
    },
    "move_for_test_x":{
        "speed":90,
        "target":5
    },
    "move_for_test_y":{
        "speed":90,
        "target":0.5
    },
    "move_for_test_z":{
        "speed":360,
        "target":15
    },
    "move_for_test_door":{
        "speed":90,
        "target":1.6
    },
    "potmotor_reset_move":{
        "speed":360,
    },
    "potmotor_reset_flip":{
        "speed":360,
    },
    "icemotor_resetzero":{
        "speed":360,
        "target":0,
        "direction":1
    },
    "icemotor_moveout":{
        "speed":90,
        "target":0
    },
    "icemotor_closedoor":{
        "speed":360,
        "target":ICE_MOTOR_DOOR_TARGET_POS
    },
    "icemotor_z_outtrack":{
        "speed":MAX_Z_SPEED,
        "target":ICE_Z_OUTTRACK_POS
    },
    "icemotor_y_outtrack":{
        "speed":ICE_Y_OUTSPEED,
        "target":ICE_Y_OUTTRACK_POS
    },
    "icemotor_x_outtrack":{
        "speed":ICE_X_OUTSPEED,
        "target":ICE_X_OUTTRACK_POS
    },
    "icemotor_x_touch":{
        "speed":90,
        "target":ICE_X_TOUCH_POS
    },
    "icemotor_ml_suck":{
        "delay":1.5
    },
    "icemotor_z_safetrack":{
        "speed":MAX_Z_SPEED,
        "target":ICE_Z_SAFE_POS
    },
    "icemotor_x_safetrack":{
        "speed":ICE_X_PUTSPEED,
        "target":ICE_X_SAFE_POS
    },
    "icemotor_z_finalputpos":{
        "speed":MAX_Z_SPEED,
        "target":ICE_Z_FINALPUT_POS
    },
    "icemotor_y_finalputpos":{
        "speed":ICE_Y_PUTSPEED,
        "target":ICE_Y_FINALPUT_POS
    },
    "icemotor_x_finalputpos":{
        "speed":720,
        "target":ICE_X_FINALPUT_POS
    },
    "icemotor_z_safezero":{
        "speed":MAX_Z_SPEED,
        "target":ICE_Z_SAFEZERO
    },
    "icemotor_y_safezero":{
        "speed":360,
        "target":ICE_Y_SAFEZERO
    },    
    "icemotor_x_safezero":{
        "speed":1440,
        "target":ICE_X_SAFEZERO
    },
    "icemotor_z_flytrack":{
        "speed":3600,
        "target":ICE_Z_FLY_TRACK
    },
    "icemotor_x_safetrack_fast":{
        "speed":1800,
        "target":ICE_X_SAFE_POS
    },
    "icemotor_z_testpoint":{
        "speed":360,
        "target":3
    },
    "icemotor_y_testpoint":{
        "speed":360,
        "target":1
    },
    "icemotor_x_testpoint":{
        "speed":360,
        "target":6
    },
    "icemotor_x_testpoint3":{
        "speed":360,
        "target":7
    },
    "icemotor_z_testpoint4":{
        "speed":360,
        "target":5
    },
    "icemotor_z_rebounce":{
        "speed":720,
        "target":ORGSET_ICE_Z_REBOUNCE
    },
    "icemotor_y_rebounce":{
        "speed":360,
        "target":ORGSET_ICE_Y_REBOUNCE
    },
    "icemotor_x_rebounce":{
        "speed":360,
        "target":ORGSET_ICE_X_REBOUNCE
    },
    "icemotor_d_rebounce":{
        "speed":360,
        "target":ORGSET_ICE_D_REBOUNCE
    },
    "icemotor_x_getsafe_pos":{
        "speed":ICE_X_GET_SPEED,
        "target":ICE_X_GET_SAFEPOS
    },
    "icemotor_y_getsafe_pos":{
        "speed":ICE_Y_GET_SPPED,
        "target":ICE_Y_GET_SAFEPOS
    },
    "icemotor_z_getsafe_pos":{
        "speed":ICE_Z_GET_SPEED,
        "target":ICE_Z_GET_SAFEPOS
    },
    "icemotor_x_get_touch":{
        "speed":90,
        "target":ICE_X_GET_TOUCH
    },
    "icemotor_x_throwsafe_pos":{
        "speed":ICE_X_THROW_SPEED,
        "target":ICE_X_THROW_POS
    },
    "icemotor_y_throwsafe_pos":{
        "speed":ICE_Y_THROW_SPEED,
        "target":ICE_Y_THROW_POS
    },
    "icemotor_z_throwsafe_pos":{
        "speed":MAX_Z_SPEED,
        "target":ICE_Z_THROW_POS
    },
    "icemotor_s_rebounce":{
        "speed":ICE_SPIN_SPEED,
        "target":ORGSET_ICE_S_REBOUNCE
    },
    "icemotor_s_gozero":{
        "speed":ICE_SPIN_SPEED,
        "target":0
    },
    "icemotor_s_rotate":{
        "speed":ICE_SPIN_SPEED,
        "target":ICE_SPIN_ROTATE_TARGET,
        "delay":1.5
    },
    "icemotor_x_putsafe_pos":{
        "speed":360,
        "target":ICE_X_STAY_POS
    },
    "icemotor_y_putsafe_pos":{
        "speed":360,
        "target":ICE_Y_STAY_POS
    },
    "icemotor_z_putsafe_pos":{
        "speed":MAX_Z_SPEED,
        "target":ICE_Z_STAY_POS
    },
    "icemotor_z_readyput_pos":{
        "speed":MAX_Z_SPEED,
        "target":ICE_Z_SAFE_READY_PUT
    },
    "icemotor_z_finalput_pos":{
        "speed":360,
        "target":ICE_Z_FINAL_PUT
    },
    "icemotor_sk_x":{
        "speed":720,
        "target":ICE_SK_POS1_X
    },
    "icemotor_sk_y":{
        "speed":720,
        "target":ICE_SK_POS1_Y
    },
    "icemotor_sk_z":{
        "speed":3600,
        "target":ICE_SK_POS1_Z
    },
    "icemotor_sk_z_ready":{
        "speed":720,
        "target":ICE_SK_POS1_Z_READY
    },    
    "icemotor_sk_z_final":{
        "speed":360,
        "target":ICE_SK_POS1_Z_FINAL
    },
    "icemotor_sk_do":{
        "delay":5
    },
    "icemotor_x_sksafe_pos":{
        "speed":720,
        "target":ICE_SK_POS1_SHAKE_X
    },
    "icemotor_y_sksafe_pos":{
        "speed":720,
        "target":ICE_SK_POS1_SHAKE_Y
    },
    "icemotor_z_sksafe_pos":{
        "speed":3600,
        "target":ICE_SK_POS1_SHAKE_Z
    },
    "potmotor_reset_rebounce":{
        "speed":360,
        "target":POT_RESET_REBOUNCE
    },
    "potmotor_reset_move_finally":{
        "speed":POT_H_RESET_SPEED,
        "target":0
    },
    "potmotor_reset_flip_finally":{
        "speed":POT_V_RESET_SPEED,
        "target":0
    },
    "icemotor_resetzero_finally":{
        "speed":90,
        "target":0
    },
    "icemotor_resetzero_fast":{
        "speed":720,
        "target":0
    },
    "go_track_end":{
        "speed":360,
        "target":0
    },
    "go_track_start":{
        "speed":360,
        "target":0
    }
}


# 锅电机资源映射：pot_id -> 动作字母 -> (board_id, motor_id)
POT_MOTOR_RESOURCE_MAP = {
    1: {
        "h": (BOARDTYPE_STEP, POT1_MOVE_MOTOR),
        "v": (BOARDTYPE_STEP, POT1_FLIP_MOTOR),
        "s": (BOARDTYPE_SPIN, POT1_SPIN_MOTOR),
    },
    2: {
        "h": (BOARDTYPE_STEP, POT2_MOVE_MOTOR),
        "v": (BOARDTYPE_STEP, POT2_FLIP_MOTOR),
        "s": (BOARDTYPE_SPIN, POT2_SPIN_MOTOR),
    },
}

# 冰柜电机资源映射
ICE_MOTOR_RESOURCE_MAP = {
    "x": (BOARDTYPE_ICE, ICE_MOTOR_X),
    "y": (BOARDTYPE_ICE, ICE_MOTOR_Y),
    "z": (BOARDTYPE_ICE, ICE_MOTOR_Z),
    "d": (BOARDTYPE_ICE, ICE_MOTOR_DOOR),
    "s": (BOARDTYPE_ICE, ICE_MOTOR_SPIN),
    "ml":(BOARDTYPE_ICE_DC, ICE_DC_MAGL),    
    "mr":(BOARDTYPE_ICE_DC, ICE_DC_MAGR),    
    "sk":(BOARDTYPE_ICE_DC, ICE_DC_SK)     
}


# 不允许进行参数覆盖的动作白名单
ACTION_OVERRIDE_WHITE_LIST = {
    "move_to_wait",
    "move_to_track",
}


TIMEOUT = 60 #电机单步动作超时,单位秒

# 优先级定义（越小越优先）
PRIORITY_EMERGENCY = 0
PRIORITY_CONTROL = 1
PRIORITY_NORMAL = 2

#RS485最大队列命令缓冲数量
MAX_CMD_NUMS = 5000

#开发测试环境端口配置(虚拟串口)
DEV_STEP_PORT = "COM2"
DEV_FEED_PORT = "COM3"
DEV_SPIN_PORT = "COM4"
DEV_ICE_PORT  = "COM5"
DEV_HEATER_PORT = "COM100"
DEV_ICEDC_PORT = "COM101"


#生产环境端口波动率设置
STEP_BAUT_RATE = 115200
FEED_BAUT_RATE = 9600
HEATER_BAUT_RATE = 9600
ICEDC_BAUT_RATE = 9600

STEP_PORT   = "COM6"
FEED_PORT   = "COM7"
SPIN_PORT   = "COM8"
ICE_PORT    = "COM11"
ICEDC_PORT  = "COM12"
THERMAL_PORT = "COM19"
HEATER_PORT = "COM10"


STATEMACHINE_INTERVAL = 0.05  #状态机主循环频率
BOARD_TIMEOUT = 1.0  # 生产环境可修改为1.0
MOTION_INTERVAL = 0.05  #动态调速度等参数控制器
MOCK_INTERVAL = 0.05   #模拟频率

STEP_POLLING_INTERVAL = 0.1    #步进电机轮询间隔时间
SPIN_POLLING_INTERVAL = 0.1    #旋转电机轮询间隔时间
FEEDER_POLLING_INTERVAL = 0.1  #加料电机轮询间隔时间
ICE_POLLING_INTERVAL  = 0.05   #冰柜电机轮询间隔时间
HEATER_POLLING_INTERVAL = 0.5  #加热板轮询间隔时间

VAR_MIN_SPEED = 100
VAR_MAX_SPEED = 300