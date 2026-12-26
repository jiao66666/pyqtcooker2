let toastTimer = null;
export const systemModule = {
    data: {
        selectedSpeed: 360,
        connectStatus: {
            title: '未使能',
            type: 'default'
        },
        toast: {
            message: '',
            type: 'info',
            visible: false
        },
        // 系统反馈消息
        messageHistory: [],
        nextMessageId: 1,
        maxMessageHistory: 500,
        // 命令历史
        commandHistory: {
            commandHistory: []
        }
    },

    methods: {
        // 连接炒菜机串口
        async connect() {
            try {
                const response = await fetch('/connect', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({})
                });

                const data = await response.json();

                if (data.status === "success") {
                    this.updateConnectStatus(
                        "已使能",
                        "connect_status_connected"
                    );
                }

                this.addMessage(data.message,2000,'success');

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("抛出异常");
            }
        },

        async disconnect() {

            // 二次确认
            if (!confirm('确定要断开炒菜机连接吗？')) {
                return;
            }

            try {
                const response = await fetch('/disconnect', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({})
                });

                const data = await response.json();

                if (data.status === 'success') {

                    this.updateConnectStatus(
                        '未使能',
                        'connect_status'
                    );

                    // this.clearTrajectory();
                }

                this.addMessage(data.message, 2000, 'success');

            } catch (error) {
                console.error('Disconnect error:', error);
                this.addMessage('断开连接失败', 2000, 'error');
            }
        },

        // 停止所有电机
        async stopAll() {
            try {
                const response = await fetch('/stopall', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                    })
                });

                const data = await response.json();

                this.updateConnectStatus(
                    '未使能',
                    'connect_status'
                );

                this.addMessage(data.message);

            } catch (error) {
                console.error('Error:', error);
                this.addMessage('Error starting motor.');
            }
        },
        
        async closeWebview() {
            try {
                const response = await fetch('/closeWebview', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({})
                });

                const data = await response.json();

                if (data.status === "success") {
                    this.addMessage(data.message);
                }

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("关闭窗口失败。");
            }
        },

        updateConnectStatus(title, type) {
            this.system.connectStatus.title = title;
            this.system.connectStatus.type = type;
        },

        addMessage(message, duration = 2000, type = null) {

            if (type === null) {
                if (message.includes("错误") ||
                    message.includes("失败") ||
                    message.includes("异常")) {
                    type = "error";
                }
                else if (message.includes("警告") ||
                        message.includes("注意")) {
                    type = "warning";
                }
                else if (message.includes("成功") ||
                        message.includes("完成")) {
                    type = "success";
                }
                else {
                    type = "info";
                }
            }

            this.system.toast.message = message;
            this.system.toast.type = type;
            this.system.toast.visible = true;

            this.displayMessageHistory(message)

            clearTimeout(toastTimer);

            toastTimer = setTimeout(() => {
                this.system.toast.visible = false;
            }, duration);
        },
        // ==============================
        // 系统反馈消息
        // ==============================
        // 添加消息
        displayMessageHistory(message) {

            if (message === undefined || message === null) {
                return;
            }

            this.system.messageHistory.unshift({
                id: this.system.nextMessageId++,
                timestamp: this.getTimestamp(),
                message: String(message)
            });

            // 限制历史消息数量
            if (this.system.messageHistory.length >
                this.system.maxMessageHistory) {

                this.system.messageHistory.pop();
            }
        },

        // 清空消息
        clearMessageHistory() {
            this.system.messageHistory = [];
        },
        // 显示命令历史
        addCommand(cmd, type) {
            const now = new Date().toLocaleTimeString();

            this.system.commandHistory.commandHistory.unshift({
                timestamp: now,
                message: (type == "send" ? "发送>>" : "接收<<") + cmd
            });

            if (this.system.commandHistory.commandHistory.length > 500) {
                this.system.commandHistory.commandHistory.pop();
            }
        },
        // 清空命令历史
        clearHistory() {
            this.system.commandHistory.commandHistory = [];
        },
        /**
         * 获取当前时间
         * 格式：09:58:21.235
         */
        getTimestamp() {

            const now = new Date();

            const h = String(now.getHours()).padStart(2, "0");
            const m = String(now.getMinutes()).padStart(2, "0");
            const s = String(now.getSeconds()).padStart(2, "0");
            const ms = String(now.getMilliseconds()).padStart(3, "0");

            return `${h}:${m}:${s}.${ms}`;
        },
    }
};