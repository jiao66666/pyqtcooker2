
export const commandModule = {

    data: {

        // 命令历史
        commandHistory: {
            commandHistory: []
        },

        // 通信调试
        commandDebug: {
            commandInput: "",
            communicationHistory: [],
            nextId: 1,
            maxHistory: 500
        }
    },

    methods: {

        // ==============================
        // 命令历史
        // ==============================

        addCommand(cmd, type) {
            const now = new Date().toLocaleTimeString();

            this.command.commandHistory.commandHistory.unshift({
                timestamp: now,
                message: (type == "send" ? "发送>>" : "接收<<") + cmd
            });

            if (this.command.commandHistory.commandHistory.length > 500) {
                this.command.commandHistory.commandHistory.pop();
            }
        },

        clearHistory() {
            this.command.commandHistory.commandHistory = [];
        },


        // ==============================
        // 通信调试
        // ==============================

        /**
         * 发送指令
         */
        sendCommand() {

            var boardtype = document.getElementById("boardtype");

            if (boardtype.value === "") {
                addMessage("请选择主板类型");
                return;
            }

            console.log("boardtype:", boardtype.value);

            const command = this.command.commandDebug.commandInput.trim();

            // 空指令不发送
            if (!command) {
                addMessage("请先输入命令内容");
                return;
            }

            const boardTypeName = {
                stepmotor: "步进板",
                feedermotor: "加料板",
                spinmotor: "DC板"
            };

            // 创建通信记录
            const item = {

                id: this.command.commandDebug.nextId++,

                send: {
                    timestamp: this.getTimestamp(),
                    message: command
                },

                receive: null,

                boardtype: boardTypeName[boardtype.value] || "未知主板"
            };

            // 最新记录放在最前面
            this.command.commandDebug.communicationHistory.unshift(item);

            // 限制历史数量
            if (this.command.commandDebug.communicationHistory.length >
                this.command.commandDebug.maxHistory) {

                this.command.commandDebug.communicationHistory.pop();
            }

            // 清空输入框
            this.command.commandDebug.commandInput = "";

            fetch('/testdata', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    cmd: command,
                    boardtype: boardtype.value
                })
            })
            .then(response => response.json())
            .then(data => {

                addMessage(`` + data.message);

                if (data.status == "fail") {
                    this.addReceive(data.message);
                }

            })
            .catch(error => {
                console.error('Error:', error);
                addMessage("Error starting motor.");
            });

        },


        /**
         * 添加主板返回消息
         */
        addReceive(message) {

            if (message === undefined || message === null) {
                return;
            }

            // 找到最近一条尚未收到返回的记录
            const item = this.command.commandDebug.communicationHistory.find(
                item => item.receive === null
            );

            if (!item) {
                console.warn(
                    "收到主板消息，但没有找到对应的发送记录:",
                    message
                );
                return;
            }

            // 更新返回数据
            item.receive = {
                timestamp: this.getTimestamp(),
                message: message
            };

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


        /**
         * 清空通信历史
         */
        clearCommandDebugHistory() {
            this.command.commandDebug.communicationHistory = [];
        }

    }
};
