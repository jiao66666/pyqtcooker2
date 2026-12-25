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

                //this.clearTrajectory();
            }

            this.addMessage(data.message,2000,'success');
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
                        boardtype: '1'  // 五轴板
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

            clearTimeout(toastTimer);

            toastTimer = setTimeout(() => {
                this.system.toast.visible = false;
            }, duration);
        }
    }
};