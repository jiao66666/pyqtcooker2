export const flavorModule = {

    data: {
        seconds: "0.000",
        tag: "",
        records: [],

        timer: null,
        startTime: 0,
        isRunning: false,
        pendingRecord: false
    },

    methods: {
        //长运行电机 开/关
        async longTastMotor(status) {

            const motorID = document.getElementById("tastmotorid").value;

            if (motorID === "" || isNaN(motorID)) {
                this.addMessage("请选择电机ID");
                return;
            }

            try {
                const response = await fetch('/longTastMotor', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        motorid: motorID,
                        status: status
                    })
                });

                const data = await response.json();

                this.addMessage(data.message);

                if(status==1){
                    this.startFeederInfo()
                }else{
                    this.endFeederInfo()
                }

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("长时间电机运行操作失败");
            }
        },
        //长运行电机 通过电机/开关
        async longTastMotor_byid(potid, codiment, status) {

            try {
                const response = await fetch('/longTastMotor_byid', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        potid: potid,
                        codiment: codiment,
                        status: status
                    })
                });

                const data = await response.json();

                if(status==1){
                    this.startFeederInfo()
                }else{
                    this.endFeederInfo()
                }

                this.addMessage(data.message);

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("指定电机运行操作失败");
            }
        },
        
        //限时运行电机
        async runTastMotor() {

            const motorID = document.getElementById("tastmotorid").value;

            if (motorID === "" || isNaN(motorID)) {
                this.addMessage("请选择电机ID");
                return;
            }

            const overtime = document.getElementById("tastmotorovertime").value;

            if (overtime === "" || isNaN(overtime) || parseInt(overtime) <= 0) {
                this.addMessage("请输入持续时间");
                alert("请输入持续时间!");
                return;
            }

            console.log("motorid:", motorID, "time:", overtime);

            try {
                const response = await fetch('/runtastmotor', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        motorid: motorID,
                        overtime: overtime
                    })
                });

                const data = await response.json();

                this.addMessage(data.message);

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("限时电机运行失败");
            }
        },

        // 开始计时
        startFeederInfo() {
            if (this.isRunning) return;

            this.flavor.tag = "";
            this.flavor.seconds = "0.000";
            this.flavor.pendingRecord = false;

            this.flavor.startTime = Date.now();
            this.flavor.isRunning = true;

            this.flavor.timer = setInterval(() => {
                const elapsed = (Date.now() - this.flavor.startTime) / 1000;
                this.flavor.seconds = elapsed.toFixed(3);
            }, 50);
        },

        // 停止计时
        endFeederInfo() {
            if (!this.flavor.isRunning) return;

            clearInterval(this.flavor.timer);
            this.flavor.timer = null;

            const elapsed = (Date.now() - this.flavor.startTime) / 1000;
            this.flavor.seconds = elapsed.toFixed(3);

            this.flavor.startTime = 0;
            this.flavor.isRunning = false;
            this.flavor.pendingRecord = true;
        },

        // 手动保存记录
        saveRecord() {
            if (this.flavor.isRunning || !this.flavor.pendingRecord) return;

            const tag = this.flavor.tag.trim();

            if (!tag) {
                alert("请输入运行标签！");
                return;
            }

            this.flavor.records.push({
                time: this.flavor.seconds,
                tag: tag
            });

            this.flavor.pendingRecord = false;
            this.flavor.tag = "";

            alert("记录保存成功！");
        },

        // 下载记录
        downloadRecords() {
            if (this.flavor.records.length === 0) {
                alert("暂无已保存记录！");
                return;
            }

            let content = "time\ttag\n";

            this.flavor.records.forEach(item => {
                content += `${item.time}\t${item.tag}\n`;
            });

            const blob = new Blob(
                ["\uFEFF" + content],
                { type: "text/plain;charset=utf-8" }
            );

            const url = URL.createObjectURL(blob);
            const link = document.createElement("a");

            link.href = url;
            link.download = "feeder_records.txt";

            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);

            setTimeout(() => URL.revokeObjectURL(url), 1000);
        }
    }
};