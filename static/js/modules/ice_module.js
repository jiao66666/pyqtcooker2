
export const iceModule = {

    data: {

        // ==============================
        // 普通冰柜仓储（24个储位）
        // ==============================

        storage: {

            // 左侧：13-24
            iceStorageLeft: Array.from({length: 12}, (_, i) => ({
                id: i + 13,
                full: false,
                selected: false
            })),

            // 右侧：1-12
            iceStorageRight: Array.from({length: 12}, (_, i) => ({
                id: i + 1,
                full: false,
                selected: false
            })),

            selectedStorageId: null
        },


        // ==============================
        // 研磨仓储（4个储位）
        // ==============================

        storageSK: {

            iceStorageSK: Array.from({length: 4}, (_, i) => ({
                id: i + 1,
                full: false,
                selected: false
            })),

            selectedStorageId: null
        },

        selectedMotorid : 0,
        inputedSpeed:360,
        targetPos:0,
        repeat_times:1,
        repeat_target:0,

        skTaskRepeat:1,
        skStorageId:1,
        taskSpeedX:360,
        taskSpeedY:360,
        taskSpeedZ:360,
        taskRepeat:1,
        stepIndexSk:0,
        stepIndexGet:0,
        stepIndexPut:0,
        storageId:1
    },


    methods: {
        // 绝对值运行电机
        async runIceMotor() {

            const motorid = this.ice.selectedMotorid;
            const speed = this.ice.inputedSpeed;
            const circle = this.ice.targetPos;

            console.log("current motorid is:", motorid);
            console.log("选中圈数值是:", circle);

            if (circle === "" || isNaN(circle)) {
                alert("请输入有效的绝对位置值！");
                return;
            }

            if (Number(circle) > 8) {
                alert("绝对位置值不合法！");
                return;
            }

            try {
                const response = await fetch('/runIceMotor', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        motorid: motorid,
                        circle: circle,
                        speed: speed
                    })
                });

                const data = await response.json();

                this.addMessage(data.message);

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("Error starting motor.");
            }
        },

        // 限位回零运行
        async zeroIceMotor() {

            const motorid = this.ice.selectedMotorid;

            try {
                const response = await fetch('/zeroIceMotor', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        motorid: motorid
                    })
                });

                const data = await response.json();

                this.addMessage(data.message);

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("Error starting motor.");
            }
        },

        // 冰柜电机出回（出：远离限位方向，回：靠近限位方向）
        async goInOutIceMotor(directionstr) {

            const motorid = this.ice.selectedMotorid;
            const speed = this.system.selectedSpeed;

            console.log("选中速度值是:", speed);
            console.log("motorid:", motorid);

            try {
                const response = await fetch('/goInOutIceMotor', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        directionstr: directionstr,
                        motorid: motorid,
                        speed: speed
                    })
                });

                const data = await response.json();

                this.addMessage(data.message);

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("Error starting motor.");
            }
        },

        // 暂停指定冰柜电机
        async pauseIceMotorByid() {

            const motorid = this.ice.selectedMotorid;

            try {
                const response = await fetch('/pauseIceMotor', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        motorid: motorid
                    })
                });

                const data = await response.json();

                this.addMessage(data.message);

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("Error starting motor.");
            }
        },

        // 冰柜直流电机控制
        async CtrIceMotorDC(motorid, status) {

            try {
                const response = await fetch('/longIceDCMotor', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        motorid: motorid,
                        status: status
                    })
                });

                const data = await response.json();

                this.addMessage(data.message);

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("Error starting motor.");
            }
        },


        // 冰柜电机复位
        async resetIceMotor(positive) {

            const motorid = this.ice.selectedMotorid;
            const speed = this.ice.inputedSpeed;

            console.log("motorid:", motorid);
            console.log("选中速度值是:", speed);
            console.log("获取参数 positive:", positive, "motorid:", motorid);

            try {
                const response = await fetch('/resetIceMotor', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        positive: positive,
                        motorid: motorid,
                        speed: speed
                    })
                });

                const data = await response.json();

                this.addMessage(data.message);

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("Error starting motor.");
            }
        },

        // 冰柜电机长距离运行
        async runlongIceMotor(positive) {

            const motorid = this.ice.selectedMotorid;
            const speed = this.system.selectedSpeed;
           
            try {
                const response = await fetch('/runlongIceMotor', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        positive: positive,
                        motorid: motorid,
                        speed: speed
                    })
                });

                const data = await response.json();

                this.addMessage(data.message);

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("Error starting motor.");
            }
        },       
        
        // 暂停冰柜电机
        async pauseIceMotor() {

            const motorid = this.ice.selectedMotorid;

            console.log("motorid:", motorid);

            try {
                const response = await fetch('/pauseIceMotor', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        motorid: motorid
                    })
                });

                const data = await response.json();

                this.addMessage(data.message);

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("Error starting motor.");
            }
        },       
        

        // 冰柜电机重复任务测试
        async testIceMotorTaskRepeat(actionname) {

            const motorid = this.ice.selectedMotorid;
            const speed = this.ice.inputedSpeed;
            const repeat = this.ice.repeat_times;
            const circle = this.ice.repeat_target;

            console.log(
                "选中圈数值是:", circle,
                "repeat:", repeat,
                "speed:", speed,
                "motorid:", motorid
            );

            if (circle === "" || isNaN(circle) || Number(circle) <= 0) {
                alert("请输入有效的绝对位置值！");
                return;
            }

            if (repeat === "" || isNaN(repeat) || Number(repeat) <= 0) {
                alert("请输入有效的重复值！");
                return;
            }

            try {
                const response = await fetch('/testIceMotorTaskRepeat', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        action: actionname,
                        motorid: motorid,
                        speed: speed,
                        repeat: repeat,
                        target: circle
                    })
                });

                const data = await response.json();

                this.addMessage(data.message);

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("Error starting motor.");
            }
        },


        // 设置冰柜电机零点
        async handleSetZero(motorid) {

            try {
                const response = await fetch('/handleSetZero', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        motorid: motorid
                    })
                });

                const data = await response.json();

                this.addMessage(data.message);

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("Error starting motor.");
            }
        },     
        
        // 设置当前选中冰柜电机零点
        async handleSetZero_BySelected() {

            const motorid = this.ice.selectedMotorid;

            try {
                const response = await fetch('/handleSetZero', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        motorid: motorid
                    })
                });

                const data = await response.json();

                this.addMessage(data.message);

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("Error starting motor.");
            }
        },  
        
        
        // 冰柜电机轨迹测试
        async testIceTrack() {

            const motorid = this.ice.selectedMotorid;
            const repeat = this.ice.repeat_times;
            const target = this.ice.repeat_target;
            const speed = this.ice.inputedSpeed;

            console.log("选中速度值是:", speed);

            if (speed === "" || isNaN(speed)) {
                alert("请输入有效的绝对位置值！");
                return;
            }

            if (Number(speed) > 3600 || Number(speed) <= 0) {
                alert("绝对位置值不合法！");
                return;
            }

            try {
                const response = await fetch('/testIceTrack', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        motorid: motorid,
                        repeat: repeat,
                        target: target,
                        speed: speed
                    })
                });

                const data = await response.json();

                this.addMessage(data.message);

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("Error starting motor.");
            }
        },        
        //移动到指定研磨位
        async go_sk_pos() {
            try {
                const response = await fetch('/test_sk_action', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        action: "test_sk_gopos",
                        repeat: 1
                    })
                });

                const data = await response.json();

                this.addMessage(`${data.message}`);

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("Error starting motor.");
            }
        },
        //重复研磨动作
        async repeat_sk_action() {
            const repeat = this.ice.skTaskRepeat;

            if (isNaN(repeat) || Number(repeat) <= 0) {
                alert("请输入有效的重复值！");
                return;
            }

            console.log("repeatnums:" + repeat);

            try {
                const response = await fetch('/test_sk_action', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        repeat: repeat,
                        action: "test_sk_repeat"
                    })
                });

                const data = await response.json();

                this.addMessage(`${data.message}`);

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("Error starting motor.");
            }
        },        

        async iceMotorTaskByStep(taskname) {

            const speed_x = this.ice.taskSpeedX;
            console.log("speed:", speed_x);

            if (speed_x === "" || isNaN(speed_x)) {
                alert("请输入有效的速度值！");
                return;
            }

            if (Number(speed_x) > 3600 || Number(speed_x) <= 0) {
                alert("速度值不合法！");
                return;
            }

            const speed_y = this.ice.taskSpeedY;
            console.log("speed:", speed_y);

            if (speed_y === "" || isNaN(speed_y)) {
                alert("请输入有效的速度值！");
                return;
            }

            if (Number(speed_y) > 3600 || Number(speed_y) <= 0) {
                alert("速度值不合法！");
                return;
            }

            const speed_z = this.ice.taskSpeedZ;
            console.log("speed:", speed_z);

            if (speed_z === "" || isNaN(speed_z)) {
                alert("请输入有效的速度值！");
                return;
            }

            if (Number(speed_z) > 10800 || Number(speed_z) <= 0) {
                alert("速度值不合法！");
                return;
            }

            const repeat = this.ice.taskRepeat;

            if (repeat === "" || isNaN(repeat) || Number(repeat) <= 0) {
                alert("请输入有效的重复值！");
                return;
            }

            console.log("repeatnums:" + repeat);

            const pos = this.ice.skStorageId;
            console.log("position", pos);

            let index;

            if (taskname === "ice_put_task") {
                index = this.ice.stepIndexPut;
            } else if (taskname === "ice_get_task") {
                index = this.ice.stepIndexGet;
            } else if (taskname === "ice_sk_task") {
                index = this.ice.stepIndexSk;
            } else {
                alert("序号值非法！");
                return;
            }

            console.log("index", index);

            try {
                const response = await fetch('/iceMotorTaskByStep', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        speed_x: speed_x,
                        speed_y: speed_y,
                        speed_z: speed_z,
                        pos: pos,
                        index: index,
                        taskname: taskname
                    })
                });

                const data = await response.json();

                this.addMessage(`${data.message}`);

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("Error starting motor.");
            }
        },

        async iceMotorTask_SK(taskname) {

            const repeat = this.ice.skTaskRepeat;

            if (repeat === "" || isNaN(repeat) || Number(repeat) <= 0) {
                alert("请输入有效的重复值！");
                return;
            }

            console.log("repeatnums:" + repeat);

            const pos = this.ice.skStorageId;

            console.log("position", pos);

            try {
                const response = await fetch('/iceMotorTask_SK', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        taskname: taskname,
                        repeat: repeat,
                        pos: pos
                    })
                });

                const data = await response.json();

                this.addMessage(`${data.message}`);

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("Error starting motor.");
            }
        },        
        async zeroIceMotorAll() {
            try {
                const response = await fetch('/zeroIceMotorAll', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({})
                });

                const data = await response.json();

                this.addMessage(`${data.message}`);

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("Error starting motor.");
            }
        },
        async iceMotorTask(taskname) {

            const speed_x = this.ice.taskSpeedX;
            console.log("speed:", speed_x);

            if (speed_x === "" || isNaN(speed_x)) {
                alert("请输入有效的速度值！");
                return;
            }

            if (Number(speed_x) > 3600 || Number(speed_x) <= 0) {
                alert("速度值不合法！");
                return;
            }

            const speed_y = this.ice.taskSpeedY;
            console.log("speed:", speed_y);

            if (speed_y === "" || isNaN(speed_y)) {
                alert("请输入有效的速度值！");
                return;
            }

            if (Number(speed_y) > 3600 || Number(speed_y) <= 0) {
                alert("速度值不合法！");
                return;
            }

            const speed_z = this.ice.taskSpeedZ;
            console.log("speed:", speed_z);

            if (speed_z === "" || isNaN(speed_z)) {
                alert("请输入有效的速度值！");
                return;
            }

            if (Number(speed_z) > 10800 || Number(speed_z) <= 0) {
                alert("速度值不合法！");
                return;
            }

            const repeat = this.ice.taskRepeat;

            if (repeat === "" || isNaN(repeat) || Number(repeat) <= 0) {
                alert("请输入有效的重复值！");
                return;
            }

            console.log("repeatnums:" + repeat);

            const pos = this.ice.storageId;
            console.log("position", pos);

            try {
                const response = await fetch('/iceMotorTask', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        speed_x: speed_x,
                        speed_y: speed_y,
                        speed_z: speed_z,
                        repeat: repeat,
                        pos: pos,
                        taskname: taskname
                    })
                });

                const data = await response.json();

                this.addMessage(`${data.message}`);

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("Error starting motor.");
            }
        },
        // ==================================================
        // 普通冰柜仓储
        // ==================================================

        // 获取全部储位
        getAllStorage() {
            return [
                ...this.ice.storage.iceStorageLeft,
                ...this.ice.storage.iceStorageRight
            ];
        },


        // 设置单个储位空满状态
        setIceStorage(id, full) {

            const item = this.getAllStorage()
                .find(item => item.id === id);

            if (!item) {
                console.warn(`储位 ${id} 不存在`);
                return false;
            }

            item.full = Boolean(full);

            return true;
        },


        // 批量设置24个储位状态
        setAllIceStorage(states) {

            if (!Array.isArray(states) || states.length !== 24) {
                console.warn("储位状态必须包含24个元素");
                return false;
            }

            const allItems = [
                ...this.ice.storage.iceStorageRight,
                ...this.ice.storage.iceStorageLeft
            ];

            allItems.forEach((item, index) => {
                item.full = Boolean(states[index]);
            });

            return true;
        },


        // 选择储位
        selectIceStorage(id) {

            const item = this.getAllStorage()
                .find(item => item.id === id);

            if (!item) {
                console.warn(`储位 ${id} 不存在`);
                return false;
            }

            this.getAllStorage().forEach(item => {
                item.selected = false;
            });

            item.selected = true;

            this.ice.storage.selectedStorageId = id;

            return true;
        },


        // 获取当前选中的储位编号
        getSelectedStorage() {
            return this.ice.storage.selectedStorageId;
        },


        // 放
        icePut() {

            const storageId = this.getSelectedStorage();

            if (storageId === null) {
                console.warn("请先选择储位");
                this.addMessage("请先选择储位");
                return;
            }

            const item = this.getAllStorage()
                .find(item => item.id === storageId);

            if (item.full) {
                console.warn(`储位 ${storageId} 已被占用，不能放入`);
                this.addMessage(`储位 ${storageId} 已被占用，不能放入`);
                return;
            }

            console.log("执行放入操作，目标储位：", storageId);

            fetch('/iceMotorControl', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    pos: storageId,
                    taskname: "ice_put_task"
                })
            })
            .then(response => response.json())
            .then(data => {
                this.addMessage(`` + data.message);
            })
            .catch(error => {
                console.error('Error:', error);
                this.addMessage("Error starting motor.");
            });
        },


        // 取
        iceTake() {

            const storageId = this.getSelectedStorage();

            if (storageId === null) {
                console.warn("请先选择储位");
                this.addMessage("请先选择储位");
                return;
            }

            const item = this.getAllStorage()
                .find(item => item.id === storageId);

            if (!item.full) {
                console.warn(`储位 ${storageId} 为空，不能取出`);
                this.addMessage(`储位 ${storageId} 为空，不能取出`);
                return;
            }

            console.log("执行取出操作，目标储位：", storageId);

            fetch('/iceMotorControl', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    pos: storageId,
                    taskname: "ice_get_task"
                })
            })
            .then(response => response.json())
            .then(data => {
                this.addMessage(`` + data.message);
            })
            .catch(error => {
                console.error('Error:', error);
                this.addMessage("Error starting motor.");
            });
        },


        // ==================================================
        // 研磨仓储
        // ==================================================

        // 获取全部研磨储位
        getAllStorageSK() {
            return [
                ...this.ice.storageSK.iceStorageSK
            ];
        },


        // 设置单个研磨储位空满状态
        setIceStorageSK(id, full) {

            const item = this.getAllStorageSK()
                .find(item => item.id === id);

            if (!item) {
                console.warn(`研磨储位 ${id} 不存在`);
                return false;
            }

            item.full = Boolean(full);

            return true;
        },


        // 批量设置4个研磨储位状态
        setAllIceStorageSK(states) {

            if (!Array.isArray(states) || states.length !== 4) {
                console.warn("研磨储位状态必须包含4个元素");
                return false;
            }

            const allItems = this.getAllStorageSK();

            allItems.forEach((item, index) => {
                item.full = Boolean(states[index]);
            });

            return true;
        },


        // 选择研磨储位
        selectIceStorageSK(id) {

            const item = this.getAllStorageSK()
                .find(item => item.id === id);

            if (!item) {
                console.warn(`研磨储位 ${id} 不存在`);
                return false;
            }

            this.getAllStorageSK().forEach(item => {
                item.selected = false;
            });

            item.selected = true;

            this.ice.storageSK.selectedStorageId = id;

            return true;
        },


        // 获取当前选中的研磨储位编号
        getSelectedStorageSK() {
            return this.ice.storageSK.selectedStorageId;
        },


        // 研磨放入
        icePutSK() {

            const storageId = this.getSelectedStorageSK();

            if (storageId === null) {
                console.warn("请先选择研磨储位");
                this.addMessage("请先选择储位");
                return;
            }

            const item = this.getAllStorageSK()
                .find(item => item.id === storageId);

            if (item.full) {
                console.warn(`研磨储位 ${storageId} 已被占用，不能放入`);
                this.addMessage(`研磨储位 ${storageId} 已被占用，不能放入`);
                return;
            }

            console.log("执行研磨放入操作，目标储位：", storageId);

            fetch('/iceMotorSKControl', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    pos: storageId,
                    taskname: "ice_sk_put_task"
                })
            })
            .then(response => response.json())
            .then(data => {
                this.addMessage(`` + data.message);
            })
            .catch(error => {
                console.error('Error:', error);
                this.addMessage("Error starting motor.");
            });
        },


        // 研磨取出
        iceTakeSK() {

            const storageId = this.getSelectedStorageSK();

            if (storageId === null) {
                console.warn("请先选择研磨储位");
                this.addMessage("请先选择储位");
                return;
            }

            const item = this.getAllStorageSK()
                .find(item => item.id === storageId);

            if (!item.full) {
                console.warn(`研磨储位 ${storageId} 为空，不能取出`);
                this.addMessage(`研磨储位 ${storageId} 为空，不能取出`);
                return;
            }

            console.log("执行研磨取出操作，目标储位：", storageId);

            fetch('/iceMotorSKControl', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    pos: storageId,
                    taskname: "ice_sk_get_task"
                })
            })
            .then(response => response.json())
            .then(data => {
                this.addMessage(`` + data.message);
            })
            .catch(error => {
                console.error('Error:', error);
                this.addMessage("Error starting motor.");
            });
        }

    }
};
