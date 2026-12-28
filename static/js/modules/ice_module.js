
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
        repeat_target:0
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
        async zeroIceMotorDC(motorid, status) {

            try {
                const response = await fetch('/longTastMotor', {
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
        
        
        // 冰柜电机任务测试
        async testIceMotorTask(actionname) {

            try {
                const response = await fetch('/testIceMotorTask', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        action: actionname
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
