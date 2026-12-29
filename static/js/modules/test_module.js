export const testModule = {
    data: {
        
    },
    methods: {
        async testaction(pot, action) {
            console.log("获取参数pot:" + pot + "|action:" + action);

            try {
                const response = await fetch('/testaction', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        pot: pot,
                        action: action
                    })
                });

                const data = await response.json();

                this.addMessage(`${data.message}`);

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

        async iceMotorParallelTest() {
            try {
                const response = await fetch('/iceMotorParallelTest', {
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
        async runlongoldIceMotor(direction) {
            const motorid = '0';

            console.log("motorid", motorid);

            const speed = this.system.selectedSpeed;

            console.log("选中速度值是:", speed);
            console.log("direction:" + direction + "motorid:" + motorid);

            try {
                const response = await fetch('/runlong', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        direction: direction,
                        motorid: motorid,
                        speed: speed
                    })
                });

                const data = await response.json();

                this.addMessage(`${data.message}`);

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("Error starting motor.");
            }
        },

        async pauseoldIceMotor() {
            const motorid = '0';

            console.log("motorid", motorid);
            console.log("now in pause");

            try {
                const response = await fetch('/pause', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        motorid: motorid
                    })
                });

                const data = await response.json();

                this.addMessage(`${data.message}`);

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("Error starting motor.");
            }
        },
        async resetoldIceMotor(positive) {
            const motorid = '0';

            console.log("motorid", motorid);

            const speed = this.system.selectedSpeed;

            console.log("选中速度值是:", speed);
            console.log("获取参数positive:" + positive + "motorid:" + motorid);

            try {
                const response = await fetch('/resetzeroPotmotor', {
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

                this.addMessage(`${data.message}`);

            } catch (error) {
                console.error('Error:', error);
                this.addMessage("Error starting motor.");
            }
        }

    }               
};