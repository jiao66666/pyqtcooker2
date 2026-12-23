// WebSocket 实例
let ws;


// WebSocket 初始化
function setupWebSocket(url) {
    ws = new WebSocket(url);

    ws.onopen = () => {
        console.log('Connected to WebSocket server');
    };

    ws.onmessage = (event) => {
        const arr = JSON.parse(event.data);

        for (const item of arr) {

            if (item.type == "potcordinate" || item.type == "icecordinate") {
                app.updateMotorData(item.type, item.motor_id, item.position);

            } else if (item.type == "command") {
                app.addCommand(item.info, "send");
                updatePotCommand(item.potid, item.info);

            } else if (item.type == "recv_info") {
                app.addCommand(item.info, "recv");

            } else if (item.type == "trajectory") {
                trajectory.addPoint(item.potid, item.x, item.y);

            } else if (item.type == "system_state") {
                if (item.started) {
                    updateConnectStatus("已使能", "connect_status_connected");
                    app.startMachineTime(item.start_time);
                } else {
                    updateConnectStatus("未使能", "connect_status");
                    app.resetMachineTime();
                }

            } else if (item.type == "testdata") {
                app.addReceive(item.msg);

            } else if (item.type == "ice_recovery_required") {
                addMessage(item.info.message);

            } else if (item.type == "ice_storage_status_updated") {
                app.setAllIceStorage(item.info.states);

            } else if (item.type == "system_message") {
                addMessage(item.info.message);

            } else if (item.type == "heaterinfo") {
                app.updateHeaterInfo(item.info);

            } else if (item.type == "thermal_data") {
                app.updateThermalInfo(item.info);
            }
        }
    };

    ws.onerror = (error) => {
        console.error('WebSocket Error: ', error);
    };

    ws.onclose = () => {
        console.log('WebSocket connection closed');
    };
}


// 点击按钮启动 WebSocket 连接
function startWebSocket() {
    if (!ws || ws.readyState === WebSocket.CLOSED) {
        setupWebSocket('ws://192.168.31.188:8765');  // 如果 WebSocket 没有连接，才启动连接
        console.log('WebSocket connection established');
    } else {
        console.log('WebSocket is already connected.');
    }
}
