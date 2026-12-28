export const potModule = {
    data: {
        heater: {
            power: 0,
            temp: 0,
            input: 0,
            output: 0,
            error: 0
        },

        thermal: {
            max: 0,
            min: 0,
            avg: 0,
            fix: 0
        },

        // 电机位置
        motor: {
            motor1_flip: 0.0,
            motor1_level: 0.0,
            motor2_flip: 0.0,
            motor2_level: 0.0,

            icemotor_x: 0.0,
            icemotor_y: 0.0,
            icemotor_z: 0.0,
            icemotor_door: 0.0,
            icemotor_spin: 0.0
        },

        // 炒菜机运行时间
        machine: {
            time_ellapse: "0天 0时 0分 0秒",
            machineTimer: null,
            machineStartTime: null,
            machineStarted: false
        },

        selectedPotnum:1,
        selectedCodiment:'water',
        pickupVol:10,

        // 电机按键状态
        motorPressed: {},
        //运行目标绝对圈数值
        absCircle: 0,
        speed_level:360,
        speed_flip:360,
        exec_times: 1,
        //加热功率
        heaterPower: 20,
        //旋转速度和时长
        dcSpeed:1000,
        dcTime:5000
    },

    methods: {

        // 直流电机测试控制
        async testDC_command(command, pot, direction = 1) {

            const dc_speed = this.pot.dcSpeed;
            const dc_time = this.pot.dcTime;

            if (dc_speed === "" || isNaN(dc_speed) || Number(dc_speed) <= 0) {
                alert("请输入有效的速度！");
                return;
            }

            if (dc_time === "" || isNaN(dc_time) || Number(dc_time) <= 0) {
                alert("请输入有效的持续时间！");
                return;
            }

            if (Number(dc_speed) > 3000) {
                alert("超出最大有效速度！");
                return;
            }

            console.log("选中速度值是:", dc_speed);
            console.log("选中持续时间是:", dc_time);

            try {
                const response = await fetch('/testdc_command', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        dc_speed: dc_speed,
                        dc_time: dc_time,
                        command: command,
                        pot: pot,
                        direction: direction
                    })
                });

                const data = await response.json();

                this.addMessage(data.message);

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("Error starting motor.");
            }
        },        

        // 长运行启动电机
        async startMotor(potnum, directionstr) {

            const key = `${potnum}_${directionstr}`;

            console.log("start current key:" + key);

            // 已经按下了，不重复启动
            if (this.pot.motorPressed[key]) {
                console.log("不用重复触发");
                return;
            }

            this.pot.motorPressed[key] = true;

            try {
                // 获取选中速度
                const speed = this.system.selectedSpeed;

                // 获取电机信息
                const motorObj = this.getMotorInfo(potnum, directionstr);

                if (motorObj == null) {
                    console.log("获取电机信息失败");
                    this.pot.motorPressed[key] = false;
                    return;
                }

                const response = await fetch('/runlong', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        motorid: motorObj.motor,
                        direction: motorObj.direction,
                        speed: speed
                    })
                });

                const data = await response.json();

                this.addMessage(data.message);

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("启动电机失败。");

                this.pot.motorPressed[key] = false;
            }
        },


        // 长运行暂停电机
        async pauseMotor(potnum, directionstr) {

            const key = `${potnum}_${directionstr}`;

            console.log("【pause current key】:" + key);

            // 没有按下，不重复停止
            if (!this.pot.motorPressed[key]) {
                console.log("不用重复触发");
                return;
            }

            this.pot.motorPressed[key] = false;

            try {

                const motorObj = this.getMotorInfo(potnum, directionstr);

                if (motorObj == null) {
                    console.log("获取电机信息失败");
                    return;
                }

                const response = await fetch('/pause', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        motorid: motorObj.motor
                    })
                });

                const data = await response.json();

                if (data.status === "success") {
                    this.addMessage(data.message);
                }

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("停止电机失败。");
            }
        },

        //复位水平或者垂直电机
        async resetMotor(potnum, directionstr) {

            // 获取电机信息
            const motorObj = this.getMotorInfo(potnum, directionstr);

            if (motorObj == null) {
                console.log("获取电机信息失败");
                return;
            }

            const speed = this.system.selectedSpeed;

            try {
                const response = await fetch('/resetmotor', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        motorid: motorObj.motor,
                        direction: motorObj.direction,
                        potnum: potnum,
                        speed: speed
                    })
                });

                const data = await response.json();

                this.addMessage(data.message);

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("电机复位失败");
            }
        },

        //复位水平和垂直电机任务
        async resetMotorPot(potnum) {

            try {
                const response = await fetch('/resetmotorpot', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        potnum: potnum
                    })
                });

                const data = await response.json();

                this.addMessage(data.message);

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("锅体电机复位失败");
            }
        },        

        //绝对值移动 
        async runMotorabs(directionstr) {

            const potnum = this.pot.selectedPotnum;

            if (potnum === "" || isNaN(potnum)) {
                this.addMessage("请选择锅号");
                return;
            }

            const speed = this.system.selectedSpeed;

            const circle = this.pot.absCircle;

            console.log("选中圈数值是:", circle);

            if (circle === "" || isNaN(circle)) {
                alert("请输入有效的绝对位置值！");
                return;
            }

            if (Number(circle) > 8 || Number(circle) < 0) {
                alert("绝对位置值不合法！");
                return;
            }

            // 获取电机信息
            const motorObj = this.getMotorInfo(potnum, directionstr);

            if (motorObj == null) {
                console.log("获取电机信息失败");
                return;
            }

            try {
                const response = await fetch('/runabs', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        motorid: motorObj.motor,
                        direction: motorObj.direction,
                        circle: circle,
                        speed: speed,
                        potnum: potnum
                    })
                });

                const data = await response.json();

                this.addMessage(data.message);

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("绝对位置电机运行失败");
            }
        },

        // 锅移动到指定位置 
        async goPos(postype) {

            const potnum = this.pot.selectedPotnum;

            if (potnum === "" || isNaN(potnum)) {
                this.addMessage("请选择锅号");
                return;
            }

            const speed = this.system.selectedSpeed;

            try {
                const response = await fetch('/gopos', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        potnum: potnum,
                        postype: postype,
                        speed: speed
                    })
                });

                const data = await response.json();

                this.addMessage(data.message);

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("移动到指定位置失败");
            }
        },     
        //执行锅任务
        async testMultiTaskabs(potnum) {


            const speed_level = this.pot.speed_level;
            if (speed_level === "" || isNaN(speed_level) || parseInt(speed_level) <= 0) {
                alert("请输入有效的水平移动速度值！");
                return;
            }

            const speed_flip = this.pot.speed_flip;
            if (speed_flip === "" || isNaN(speed_flip) || parseInt(speed_flip) <= 0) {
                alert("请输入有效的翻转移动速度值！");
                return;
            }

            
            const execute_times = this.pot.exec_times;
            if (execute_times === "" || isNaN(execute_times) || parseInt(execute_times) <= 0) {
                alert("请输入执行次数！");
                return;
            }

            console.log("选中水平移动速度值是:", speed_level);
            console.log("选中翻转移动速度值是:", speed_flip);
            console.log("执行次数是:", execute_times);

            let api;

            if(potnum==1){
                api = '/testmultitaskabs'
            }else{
                api = '/testmultitaskabs2'
            }

            try {
                const response = await fetch(api, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        speed_level: speed_level,
                        speed_flip: speed_flip,
                        repeat: execute_times
                    })
                });

                const data = await response.json();

                this.addMessage(data.message);

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("多任务绝对位置测试执行失败");
            }
        },

        //执行加热板指令
        async test_hotboard(cmd) {
            const potnum = this.pot.selectedPotnum;
            const power = this.pot.heaterPower;

            console.log("heaterpotnum is :" + potnum+"power is:"+power);

            try {
                const response = await fetch('/test_hotboard', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        cmd: cmd,
                        power: power,
                        potnum: potnum
                    })
                });

                const data = await response.json();

                this.addMessage(data.message);

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("加热板操作失败");
            }
        },
        //执行加热板附带功能 
        async test_hotboard_func(cmd) {
            const potnum = this.pot.selectedPotnum;

            console.log("heaterpotnum is :" + potnum);

            try {
                const response = await fetch('/test_hotboard_func', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        cmd: cmd,
                        potnum: potnum
                    })
                });

                const data = await response.json();

                this.addMessage(data.message);

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("加热板操作失败");
            }
        },


        //转换为具体电机和方向
        getMotorInfo(potnum, directionstr){
            if(potnum == 1){
                if(directionstr == "up"){
                    return { motor: 1, direction: 1 };
                }else if(directionstr == "down"){
                    return { motor: 1, direction: -1 };
                }else if(directionstr == "left"){
                    return { motor: 2, direction: 1 };
                }else if(directionstr == "right"){
                    return { motor: 2, direction: -1 };
                }
            }else if(potnum == 2){
                if(directionstr == "up"){
                    return { motor: 3, direction: -1 };
                }else if(directionstr == "down"){
                    return { motor: 3, direction: 1 };
                }else if(directionstr == "left"){
                    return { motor: 4, direction: 1 };
                }else if(directionstr == "right"){
                    return { motor: 4, direction: -1 };
                }
            }
            return null
        },
        // =================================================
        // 更新加热板数据
        // =================================================
        updateHeaterInfo(data) {
            this.pot.heater.power = data.power;
            this.pot.heater.temp = data.temp;
            this.pot.heater.input = data.input;
            this.pot.heater.output = data.output;
            this.pot.heater.error = data.error;
        },

        // =================================================
        // 更新热传感器数据
        // =================================================
        updateThermalInfo(data) {
            this.pot.thermal.max = data.max;
            this.pot.thermal.min = data.min;
            this.pot.thermal.avg = data.avg;
            this.pot.thermal.fix = data.fix;
        },

        // =================================================
        // 更新电机位置
        // =================================================
        updateMotorData(motortype, motor_id, position) {

            position = Number(position).toFixed(2);

            if (motortype === "potcordinate") {

                const motorMap = {
                    1: "motor1_flip",
                    2: "motor1_level",
                    3: "motor2_flip",
                    4: "motor2_level"
                };

                const key = motorMap[motor_id];

                if (key) {
                    this.pot.motor[key] = position;
                }

            } else if (motortype === "icecordinate") {

                const motorMap = {
                    0: "icemotor_x",
                    2: "icemotor_y",
                    3: "icemotor_z",
                    1: "icemotor_door",
                    4: "icemotor_spin"
                };

                const key = motorMap[motor_id];

                if (key) {
                    this.pot.motor[key] = position;
                }
            }
        },

        // =================================================
        // 根据 Python 后端提供的 start_time 开始计时
        // =================================================
        startMachineTime(startTime) {

            this.pot.machine.machineStartTime = startTime;
            this.pot.machine.machineStarted = true;

            // 防止重复创建计时器
            if (this.pot.machine.machineTimer !== null) {
                return;
            }

            this.updateMachineTime();

            this.pot.machine.machineTimer = setInterval(() => {
                this.updateMachineTime();
            }, 1000);
        },

        // =================================================
        // 更新运行时间
        // =================================================
        updateMachineTime() {

            const startTime = this.pot.machine.machineStartTime;

            if (startTime === null) {
                return;
            }

            const now = Date.now() / 1000;

            const elapsed = Math.max(
                0,
                Math.floor(now - startTime)
            );

            const days = Math.floor(elapsed / 86400);
            const hours = Math.floor((elapsed % 86400) / 3600);
            const minutes = Math.floor((elapsed % 3600) / 60);
            const seconds = elapsed % 60;

            this.pot.machine.time_ellapse =
                `${days}天 ${hours}时 ${minutes}分 ${seconds}秒`;
        },

        // =================================================
        // 重置炒菜机运行时间
        // =================================================
        resetMachineTime() {

            if (this.pot.machine.machineTimer !== null) {
                clearInterval(this.pot.machine.machineTimer);
                this.pot.machine.machineTimer = null;
            }

            this.pot.machine.machineStartTime = null;
            this.pot.machine.machineStarted = false;

            this.pot.machine.time_ellapse = "0天 0时 0分 0秒";
        }
    }
};