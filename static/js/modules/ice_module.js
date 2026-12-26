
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

        selectedMotorid : 0

    },


    methods: {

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
