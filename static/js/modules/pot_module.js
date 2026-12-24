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
        selectedCodiment:'water'
    },

    methods: {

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