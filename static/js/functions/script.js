// 保存历史消息的数组
let messageHistory = [];

// 显示历史消息的函数
function displayMessageHistory() {
    const historyContainer = document.getElementById("status-history");
    historyContainer.innerHTML = "";  // 清空历史消息区域

    // 倒序显示消息：最新的消息在最上面
    messageHistory.forEach(msg => {
        const msgDiv = document.createElement("div");
        msgDiv.classList.add("message");

        const timestampDiv = document.createElement("div");
        timestampDiv.classList.add("timestamp");
        timestampDiv.textContent = msg.timestamp;

        const messageDiv = document.createElement("div");
        messageDiv.classList.add("message-text");
        messageDiv.textContent = msg.message;

        msgDiv.appendChild(timestampDiv);
        msgDiv.appendChild(messageDiv);
        historyContainer.appendChild(msgDiv);
    });

    // 确保滚动条始终位于顶部
    historyContainer.scrollTop = 0;
}

// 记录收到的消息并显示
function addMessage(message) {
    const timestamp = new Date().toLocaleString();  // 获取当前时间戳
    messageHistory.unshift({ message, timestamp });  // 将新消息插入到历史记录的头部
    displayMessageHistory();  // 更新页面上显示的消息


       // 顶部提示
    showToast(message,3000);
}




let toastTimer = null;

function showToast(message, duration = 2000, type = null){

    // 如果没有手动指定type，则根据消息内容判断
    if(type === null){

        if(message.includes("错误") || message.includes("失败") || message.includes("异常")){
            type = "error";
        }
        else if(message.includes("警告") || message.includes("注意")){
            type = "warning";
        }
        else if(message.includes("成功") || message.includes("完成")){
            type = "success";
        }
        else{
            type = "info";
        }
    }

    const toast = document.getElementById("toastMessage");

    toast.textContent = message;

    toast.className = "toast-message";

    switch(type){
        case "success":
            toast.style.background = "#28a745";
            break;

        case "warning":
            toast.style.background = "#ffc107";
            toast.style.color = "#000";
            break;

        case "error":
            toast.style.background = "#dc3545";
            break;

        default:
            toast.style.background = "#333";
            toast.style.color = "#fff";
    }

    clearTimeout(toastTimer);

    toast.classList.add("show");

    toastTimer = setTimeout(()=>{
        toast.classList.remove("show");
    }, duration);
}


function updateConnectStatus(msg, newClass) {
    var statusDiv = document.getElementById('connect_status');
    statusDiv.textContent = msg;  // 更新内容为传入的 msg
    statusDiv.className = newClass;  // 更新 class 为传入的 newClass
}


//连接炒菜机串口
function connect() {
        fetch('/connect', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
            })
        })
        .then(response => response.json())
        .then(data => {
            if(data.status === "success"){
                updateConnectStatus("已使能","connect_status_connected");
            }
            addMessage(`${data.message}`);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("抛出异常");
        });
}

//断开连接炒菜机串口
function disconnect() {
        showDisconnectConfirm();
}


//打开串口
function openCom() {

        var port= document.getElementById("comport");
        var baut= document.getElementById("baut");
        var boardtype = document.getElementById("boardtype");  
        console.log("port:"+port.value+"||baut:"+baut.value+"||boardtype:"+boardtype.value)
 
        fetch('/openCom', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                port:port.value,
                baut:baut.value,
                boardtype:boardtype.value
            })
        })
        .then(response => response.json())
        .then(data => {
            addMessage(`${data.message}`);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("抛出异常");
        });
}


//断开串口
function closeCom() {
        var port= document.getElementById("comport");
        var baut= document.getElementById("baut");
        var boardtype = document.getElementById("boardtype");  
        console.log("port:"+port.value+"||baut:"+baut.value+"||boardtype:"+boardtype.value)
 
        fetch('/closeCom', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                port:port.value,
                baut:baut.value,
                boardtype:boardtype.value
            })
        })
        .then(response => response.json())
        .then(data => {
            addMessage(`${data.message}`);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("抛出异常");
        });
}


//发送串口指令
function sendCom() {
        var command = document.getElementById("com_command");
        var boardtype = document.getElementById("boardtype");  
        console.log("command:"+command.value+"||boardtype:"+boardtype.value)

        if (command.value === "") {
            addMessage("请输入串口指令");
            return;
        }

        fetch('/sendCom', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                boardtype:boardtype.value,
                command:command.value
            })
        })
        .then(response => response.json())
        .then(data => {
            addMessage(`${data.message}`);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("抛出异常");
        });
}


function showDisconnectConfirm(){

    document.getElementById(
        "disconnectConfirm"
    ).style.display="flex";

}


function hideDisconnectConfirm(){

    document.getElementById(
        "disconnectConfirm"
    ).style.display="none";

}



function confirmDisconnect(){


    hideDisconnectConfirm();


    fetch('/disconnect', {

        method:'POST',

        headers:{
            'Content-Type':'application/json'
        },

        body:JSON.stringify({

        })

    })


    .then(response=>response.json())


    .then(data=>{


        if(data.status==="success"){

            updateConnectStatus(
                "未使能",
                "connect_status"
            );
            clearTrajectory()
        }


        addMessage(
            `${data.message}`
        );


    })


    .catch(error=>{


        console.error(
            'Error:',
            error
        );


        addMessage(
            "Error disconnect motor."
        );


    });


}


function runTastMotor() {
        var tastMotorIDSelect = document.getElementById("tastmotorid");
        if(tastMotorIDSelect.value == "" || isNaN(tastMotorIDSelect.value)){
            addMessage("请选择电机ID");
            return;
        }

        var tastMotorOvertime = document.getElementById("tastmotorovertime");
        if(tastMotorOvertime.value == "" || isNaN(tastMotorOvertime.value) || parseInt(tastMotorOvertime.value)<=0){
            addMessage("请输入持续时间");
            alert("请输入持续时间!");
            return;
        }
        
        console.log("motorid"+tastMotorIDSelect.value+"time"+tastMotorOvertime.value)

        fetch('/runtastmotor', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                 motorid: tastMotorIDSelect.value,
                 overtime: tastMotorOvertime.value
            })
        })
        .then(response => response.json())
        .then(data => {
            addMessage(`${data.message}`);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}



function longTastMotor(status) {
        var tastMotorIDSelect = document.getElementById("tastmotorid");
        if(tastMotorIDSelect.value == "" || isNaN(tastMotorIDSelect.value)){
            addMessage("请选择电机ID");
            return;
        }

        fetch('/longTastMotor', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                 motorid: tastMotorIDSelect.value,
                 status:  status
            })
        })
        .then(response => response.json())
        .then(data => {
            addMessage(`${data.message}`);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}

function longTastMotor_byid(potid,codiment,status) {
        fetch('/longTastMotor_byid', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                 potid: potid,
                 codiment:codiment,
                 status:  status
            })
        })
        .then(response => response.json())
        .then(data => {
            addMessage(`${data.message}`);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}


let motorPressed = {};


function startMotor(potnum,directionstr) {

        const key = `${potnum}_${directionstr}`;
        console.log("start current key:"+key)
        // 已经按下了，不重复启动
        if (motorPressed[key]) {
            console.log("不用重复触发")
            return;
        }

        motorPressed[key] = true;



       // 获取 select 元素
        var speed = getSelectedValue("speed");
        //console.log("选中速度值是:", speed);
        var motorObj = getMotorInfo(potnum,directionstr);
        if(motorObj == null){
            console.log("获取电机信息失败");
            return;
        }
        fetch('/runlong', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                motorid: motorObj.motor,
                direction: motorObj.direction,
                speed: speed
            })
        })
        .then(response => response.json())
        .then(data => {
            if(data.status === "success"){
                addMessage(`${data.message}`);  // 将收到的消息保存并显示
            }else{
                addMessage(`${data.message}`);  // 将收到的消息保存并显示
            }
            
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}


// 停止电机
function pauseMotor(potnum,directionstr) {
     // 获取 select 元素
        const key = `${potnum}_${directionstr}`;
        console.log("【pause current key】:"+key)
        // 已经按下了，不重复启动
        if (!motorPressed[key]) {
            console.log("不用重复触发")
            return;
        }

        motorPressed[key] = false;

        var motorObj = getMotorInfo(potnum,directionstr);
        if(motorObj == null){
            console.log("获取电机信息失败");
            return;
        }
        fetch('/pause', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                boardtype: '1',  // 五轴板
                motorid: motorObj.motor
            })
        })
        .then(response => response.json())
        .then(data => {
            if(data.status === "success"){
                addMessage(`${data.message}`);  // 将收到的消息保存并显示
            }
            
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}




function runMotorabs(directionstr) {
      
        var potnum = getSelectedValue("potnum");
        if(potnum == "" || isNaN(potnum)){
            addMessage("请选择锅号");
            return;
        }

       var speed = getSelectedValue("speed");
       // console.log("选中速度值是:", speed);
       // 获取 select 元素
        var circle = document.getElementById("circlevalabs");
        console.log("选中圈数值是:", circle.value);

        if(circle.value == "" || isNaN(circle.value)){
            alert("请输入有效的绝对位置值！");
            return;
        }

        if(circle.value>8){
            alert("绝对位置值不合法！");
            return;
        }

        var motorObj = getMotorInfo(potnum,directionstr);
        if(motorObj == null){
            console.log("获取电机信息失败");
            return;
        }
        fetch('/runabs', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                motorid: motorObj.motor,
                direction: motorObj.direction,
                circle: circle.value,
                speed: speed,
                potnum:potnum
            })
        })
        .then(response => response.json())
        .then(data => {
             addMessage(`${data.message}`);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}


function resetMotor(potnum,directionstr) {
       // 获取 select 元素
        var motorObj = getMotorInfo(potnum,directionstr);
        if(motorObj == null){
            console.log("获取电机信息失败");
            return;
        }
        var speed = getSelectedValue("speed");
        fetch('/resetmotor', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                motorid: motorObj.motor,
                direction: motorObj.direction,
                potnum:potnum,
                speed:speed
            })
        })
        .then(response => response.json())
        .then(data => {
             addMessage(`${data.message}`);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}


function stopMotor(potnum,directionstr) {
     // 获取 select 元素

        var motorObj = getMotorInfo(potnum,directionstr);
        if(motorObj == null){
            console.log("获取电机信息失败");
            return;
        }
        fetch('/stop', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                motorid: motorObj.motor
            })
        })
        .then(response => response.json())
        .then(data => {
            if(data.status === "success"){
                addMessage(`${data.message}`);  // 将收到的消息保存并显示
            }
            
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}


function closeWebview(){
        fetch('/closeWebview', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
            })
        })
        .then(response => response.json())
        .then(data => {
            if(data.status === "success"){
                addMessage(`${data.message}`);  // 将收到的消息保存并显示
            }
            
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}



function resetMotorPot(potnum) {
     // 获取 select 元素
        fetch('/resetmotorpot', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                potnum: potnum,      
            })
        })
        .then(response => response.json())
        .then(data => {
             addMessage(`${data.message}`);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}





function stopall() {
     // 获取 select 元素
        fetch('/stopall', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                boardtype: '1',  // 五轴板
            })
        })
        .then(response => response.json())
        .then(data => {
              updateConnectStatus("未使能","connect_status");
              addMessage(`${data.message}`);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}


function testMultiTaskabs() {
      var speed_level = document.getElementById("speed_level");
        if(speed_level.value == "" || isNaN(speed_level.value) || parseInt(speed_level.value) <= 0){
            alert("请输入有效的水平移动速度值！");
            return;
        }

       var speed_flip = document.getElementById("speed_flip");
        if(speed_flip.value == "" || isNaN(speed_flip.value) || parseInt(speed_flip.value) <= 0){
            alert("请输入有效的翻转移动速度值！");
            return;
        }

     
      var acc_percent = document.getElementById("acc_percent");
        if(acc_percent.value == "" || isNaN(acc_percent.value) || parseInt(acc_percent.value) <= 0){
            alert("请输入有效加速占比值！");
            return;
        }

       var speed_percent = document.getElementById("speed_percent");
        if(speed_percent.value == "" || isNaN(speed_percent.value) || parseInt(speed_percent.value) <= 0){
            alert("请输入有效匀速占比值！");
            return;
        }

        var execute_times = document.getElementById("execute_times");
        if(execute_times.value == "" || isNaN(execute_times.value) || parseInt(execute_times.value) <= 0){
            alert("请输入执行次数！");
            return;
        }

        console.log("选中水平移动速度值是:", speed_level.value);
         console.log("选中翻转移动速度值是:", speed_flip.value);
          console.log("选中加速段占比是:", acc_percent.value);
         console.log("选中匀速段占比是:", speed_percent.value);
          console.log("执行次数是:", execute_times.value);

     // 获取 select 元素
        fetch('/testmultitaskabs', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                 speed_level: speed_level.value,  
                 speed_flip: speed_flip.value,  
                 acc_percent: acc_percent.value,
                 speed_percent: speed_percent.value,
                 repeat:execute_times.value
            })
        })
        .then(response => response.json())
        .then(data => {
              addMessage(``+data.message);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}


function testMultiTaskabs2() {
      var speed_level = document.getElementById("speed_level");
        if(speed_level.value == "" || isNaN(speed_level.value) || parseInt(speed_level.value) <= 0){
            alert("请输入有效的水平移动速度值！");
            return;
        }

       var speed_flip = document.getElementById("speed_flip");
        if(speed_flip.value == "" || isNaN(speed_flip.value) || parseInt(speed_flip.value) <= 0){
            alert("请输入有效的翻转移动速度值！");
            return;
        }

     
      var acc_percent = document.getElementById("acc_percent");
        if(acc_percent.value == "" || isNaN(acc_percent.value) || parseInt(acc_percent.value) <= 0){
            alert("请输入有效加速占比值！");
            return;
        }

       var speed_percent = document.getElementById("speed_percent");
        if(speed_percent.value == "" || isNaN(speed_percent.value) || parseInt(speed_percent.value) <= 0){
            alert("请输入有效匀速占比值！");
            return;
        }

        var execute_times = document.getElementById("execute_times");
        if(execute_times.value == "" || isNaN(execute_times.value) || parseInt(execute_times.value) <= 0){
            alert("请输入执行次数！");
            return;
        }

        console.log("选中水平移动速度值是:", speed_level.value);
         console.log("选中翻转移动速度值是:", speed_flip.value);
          console.log("选中加速段占比是:", acc_percent.value);
         console.log("选中匀速段占比是:", speed_percent.value);
        console.log("执行次数是:", execute_times.value);




     // 获取 select 元素
        fetch('/testmultitaskabs2', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                 speed_level: speed_level.value,  
                 speed_flip: speed_flip.value,  
                 acc_percent: acc_percent.value,
                 speed_percent: speed_percent.value,
                 repeat:execute_times.value
            })
        })
        .then(response => response.json())
        .then(data => {
              addMessage(``+data.message);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}

function goPos(postype) {

        var potnum = getSelectedValue("potnum");
        if(potnum == "" || isNaN(potnum)){
            addMessage("请选择锅号");
            return;
        }

        var speed = getSelectedValue("speed");
       // console.log("选中速度值是:", speed);
     // 获取 select 元素
        fetch('/gopos', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
               potnum: potnum,
               postype: postype,
               speed: speed
            })
        })
        .then(response => response.json())
        .then(data => {
              addMessage(``+data.message);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}






function enableall() {
     // 获取 select 元素
        fetch('/enableall', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                boardtype: '1',  // 五轴板
            })
        })
        .then(response => response.json())
        .then(data => {
              addMessage(`已发送串口指令`);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}




function initall() {
     // 获取 select 元素
        fetch('/initall', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                boardtype: '1',  // 五轴板
            })
        })
        .then(response => response.json())
        .then(data => {
              updateConnectStatus("已使能","connect_status_connected");
              addMessage(``+data.message);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}

function testDC_command(command,pot,direction = 1) {
     var dc_speed = document.getElementById("dc_speed");
        if(dc_speed.value == "" || isNaN(dc_speed.value) || parseInt(dc_speed.value) <= 0){
            alert("请输入有效的速度！");
            return;
        }

       var dc_time = document.getElementById("dc_time");
        if(dc_time.value == "" || isNaN(dc_time.value) || parseInt(dc_time.value) <= 0){
            alert("请输入有效的持续时间！");
            return;
        }

       if(dc_speed.value>3000){
           alert("超出最大有效速度！");
           return;
       }

      console.log("选中速度值是:", dc_speed.value);
      console.log("选中持续时间是:", dc_time.value);


     // 获取 select 元素
        fetch('/testdc_command', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                dc_speed: dc_speed.value,  
                dc_time: dc_time.value,  
                command: command,
                pot:pot,
                direction:direction
            })
        })
        .then(response => response.json())
        .then(data => {
             addMessage(``+data.message);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}


function testaction(pot,action) {
        console.log("获取参数pot:"+pot+"|action:"+action)
        fetch('/testaction', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                pot:pot,
                action:action
            })
        })
        .then(response => response.json())
        .then(data => {
             addMessage(``+data.message);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}


function resetIceMotor(positive) {
          // 获取 select 元素
        var motorid = getSelectedValue("icemotor_name");
        console.log("motorid",motorid)

         // 获取 select 元素
        var speed = getSelectedValue("speed");
        console.log("选中速度值是:", speed);
        console.log("获取参数positive:"+positive+"motorid:"+motorid)
        fetch('/resetIceMotor', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                positive:positive,
                motorid:motorid,
                speed:speed
            })
        })
        .then(response => response.json())
        .then(data => {
             addMessage(``+data.message);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}


function resetoldIceMotor(positive) {
          // 获取 select 元素
        var motorid = '0';
        console.log("motorid",motorid)

         // 获取 select 元素
        var speed = getSelectedValue("speed");
        console.log("选中速度值是:", speed);
        console.log("获取参数positive:"+positive+"motorid:"+motorid)
        fetch('/resetzeroPotmotor', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                positive:positive,
                motorid:motorid,
                speed:speed
            })
        })
        .then(response => response.json())
        .then(data => {
             addMessage(``+data.message);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}


function runlongIceMotor(positive) {
          // 获取 select 元素
        var motorid = getSelectedValue("icemotor_name");
        console.log("motorid",motorid)

         // 获取 select 元素
        var speed = getSelectedValue("speed");
        console.log("选中速度值是:", speed);
        console.log("获取参数positive:"+positive+"motorid:"+motorid)

        var constant = document.getElementById("circleice_speedconstant");
        console.log("选中圈数值是:", constant.value);

        if(constant.value == "" || isNaN(constant.value)){
            alert("请输入有效的绝对位置值！");
            return;
        }

        if(constant.value>3600 || constant.value<=0){
            alert("绝对位置值不合法！");
            return;
        }



        fetch('/runlongIceMotor', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                positive:positive,
                motorid:motorid,
                speed:Math.max(Number(speed),Number(constant.value))
            })
        })
        .then(response => response.json())
        .then(data => {
             addMessage(``+data.message);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}



function goInOutIceMotor(directionstr) {

         // 获取 select 元素
        var motorid = getSelectedValue("icemotor_name");

        var speed = getSelectedValue("speed");
        console.log("选中速度值是:", speed);
        console.log("motorid:"+motorid)

        var constant = document.getElementById("circleice_speedconstant");
        console.log("选中圈数值是:", constant.value);

        if(constant.value == "" || isNaN(constant.value)){
            alert("请输入有效的绝对位置值！");
            return;
        }

        if(constant.value>3600 || constant.value<=0){
            alert("绝对位置值不合法！");
            return;
        }


        fetch('/goInOutIceMotor', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                directionstr:directionstr,
                motorid:motorid,
                speed:Math.max(Number(speed),Number(constant.value))
            })
        })
        .then(response => response.json())
        .then(data => {
             addMessage(``+data.message);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}




function runlongoldIceMotor(direction) {
          // 获取 select 元素
        var motorid = '0';
        console.log("motorid",motorid)
         // 获取 select 元素
        var speed = getSelectedValue("speed");
        console.log("选中速度值是:", speed);
        console.log("direction:"+direction+"motorid:"+motorid)
        fetch('/runlong', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                direction:direction,
                motorid:motorid,
                speed:speed
            })
        })
        .then(response => response.json())
        .then(data => {
             addMessage(``+data.message);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}


function pauseoldIceMotor() {
          // 获取 select 元素
        var motorid = '0';
        console.log("motorid",motorid)
        console.log("now in pause")
         // 获取 select 元素
        fetch('/pause', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                motorid:motorid
            })
        })
        .then(response => response.json())
        .then(data => {
             addMessage(``+data.message);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}


function zeroIceMotor() {
          // 获取 select 元素
        var motorid = getSelectedValue("icemotor_name");

        fetch('/zeroIceMotor', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                motorid:motorid
            })
        })
        .then(response => response.json())
        .then(data => {
             addMessage(``+data.message);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}



function zeroIceMotorAll() {
          // 获取 select 元素
        fetch('/zeroIceMotorAll', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
            })
        })
        .then(response => response.json())
        .then(data => {
             addMessage(``+data.message);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}



function zeroIceMotorDC(motorid,status) {
          // 获取 select 元素
        fetch('/longTastMotor', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                motorid:motorid,
                status:status
            })
        })
        .then(response => response.json())
        .then(data => {
             addMessage(``+data.message);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}


function iceMotorParallelTest() {
        fetch('/iceMotorParallelTest', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({

            })
        })
        .then(response => response.json())
        .then(data => {
             addMessage(``+data.message);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}

function iceMotorTask(taskname) {


        var speed_x = document.getElementById("ice_taskspeed_x");
        console.log("speed:", speed_x.value);

        if(speed_x.value == "" || isNaN(speed_x.value)){
            alert("请输入有效的速度值！");
            return;
        }

        if(speed_x.value>3600 || speed_x.value<=0){
            alert("速度值不合法！");
            return;
        }

        var speed_y = document.getElementById("ice_taskspeed_y");
        console.log("speed:", speed_y.value);

        if(speed_y.value == "" || isNaN(speed_y.value)){
            alert("请输入有效的速度值！");
            return;
        }

        if(speed_y.value>3600 || speed_y.value<=0){
            alert("速度值不合法！");
            return;
        }


        var speed_z = document.getElementById("ice_taskspeed_z");
        console.log("speed:", speed_z.value);

        if(speed_z.value == "" || isNaN(speed_z.value)){
            alert("请输入有效的速度值！");
            return;
        }

        if(speed_z.value>10800 || speed_z.value<=0){
            alert("速度值不合法！");
            return;
        }


        var repeat = document.getElementById("ice_taskrepeat");
        if((isNaN(repeat.value) ||repeat.value<=0)){
            alert("请输入有效的重复值！");
            return;
        }
        console.log("repeatnums:"+repeat.value)

        var pos = document.getElementById("icestorageid");
        console.log("position",pos.value)

        fetch('/iceMotorTask', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                speed_x:speed_x.value,
                speed_y:speed_y.value,
                speed_z:speed_z.value,
                repeat:repeat.value,
                pos:pos.value,
                taskname:taskname
            })
        })
        .then(response => response.json())
        .then(data => {
             addMessage(``+data.message);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}


function iceMotorTask_SK(taskname) {

        var repeat = document.getElementById("ice_sk_taskrepeat");
        if((isNaN(repeat.value) ||repeat.value<=0)){
            alert("请输入有效的重复值！");
            return;
        }
        console.log("repeatnums:"+repeat.value)

        var pos = document.getElementById("icestorage_sk_id");
        console.log("position",pos.value)

        fetch('/iceMotorTask_SK', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                taskname:taskname,
                repeat:repeat.value,
                pos:pos.value
            })
        })
        .then(response => response.json())
        .then(data => {
             addMessage(``+data.message);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}


function iceMotorTaskByStep(taskname) {

        var speed_x = document.getElementById("ice_taskspeed_x");
        console.log("speed:", speed_x.value);

        if(speed_x.value == "" || isNaN(speed_x.value)){
            alert("请输入有效的速度值！");
            return;
        }

        if(speed_x.value>3600 || speed_x.value<=0){
            alert("速度值不合法！");
            return;
        }

        var speed_y = document.getElementById("ice_taskspeed_y");
        console.log("speed:", speed_y.value);

        if(speed_y.value == "" || isNaN(speed_y.value)){
            alert("请输入有效的速度值！");
            return;
        }

        if(speed_y.value>3600 || speed_y.value<=0){
            alert("速度值不合法！");
            return;
        }


        var speed_z = document.getElementById("ice_taskspeed_z");
        console.log("speed:", speed_z.value);

        if(speed_z.value == "" || isNaN(speed_z.value)){
            alert("请输入有效的速度值！");
            return;
        }

        if(speed_z.value>10800 || speed_z.value<=0){
            alert("速度值不合法！");
            return;
        }

        var repeat = document.getElementById("ice_taskrepeat");
        if((isNaN(repeat.value) ||repeat.value<=0)){
            alert("请输入有效的重复值！");
            return;
        }
        console.log("repeatnums:"+repeat.value)

        var pos = document.getElementById("icestorageid");
        console.log("position",pos.value)

        if(taskname == "ice_put_task"){
            var index = document.getElementById("icestepindex_put");
            console.log("index",index.value)
        }else if(taskname == "ice_get_task"){
            var index = document.getElementById("icestepindex_get");
            console.log("index",index.value)
        }else if(taskname == "ice_sk_task"){
            var index = document.getElementById("icestepindex_sk");
            console.log("index",index.value)
        }else{
            alert("序号值非法！");
            return;
        }

        fetch('/iceMotorTaskByStep', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                speed_x:speed_x.value,
                speed_y:speed_y.value,
                speed_z:speed_z.value,
                pos:pos.value,
                index:index.value,
                taskname:taskname
            })
        })
        .then(response => response.json())
        .then(data => {
             addMessage(``+data.message);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}

function handleSetZero(motorid) {

        fetch('/handleSetZero', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                motorid:motorid
            })
        })
        .then(response => response.json())
        .then(data => {
             addMessage(``+data.message);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}


function handleSetZero_BySelected() {
        var motorid = getSelectedValue("icemotor_name");
        fetch('/handleSetZero', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                motorid:motorid
            })
        })
        .then(response => response.json())
        .then(data => {
             addMessage(``+data.message);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}


function testIceTrack() {
        var motorid = getSelectedValue("icemotor_name");
        var repeat = document.getElementById("circleice_valrepeat");
        var target = document.getElementById("testrepeat_target");

        var speed = document.getElementById("circleice_speedconstant");
        console.log("选中圈数值是:", speed.value);

        if(speed.value == "" || isNaN(speed.value)){
            alert("请输入有效的绝对位置值！");
            return;
        }

        if(speed.value>3600 || speed.value<=0){
            alert("绝对位置值不合法！");
            return;
        }

        fetch('/testIceTrack', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                motorid:motorid,
                repeat:repeat.value,
                target:target.value,
                speed:speed.value
            })
        })
        .then(response => response.json())
        .then(data => {
             addMessage(``+data.message);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}

function testIceMotorTask(actionname) {
          // 获取 select 元素
        fetch('/testIceMotorTask', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                action:actionname
            })
        })
        .then(response => response.json())
        .then(data => {
             addMessage(``+data.message);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}


function testIceMotorTaskRepeat(actionname) {
          // 获取 select 元素
        var motorid = getSelectedValue("icemotor_name");
        var speed = getSelectedValue("speed");
        var speedconstant = document.getElementById("circleice_speedconstant");
        var repeat = document.getElementById("circleice_valrepeat");
        var circle = document.getElementById("circleice_valabs");
        console.log("选中圈数值是:"+circle.value+"reapeat:"+repeat.value+"speedconstant:"+speedconstant.value+"speed:"+speed+"motorid:"+motorid);

        if(isNaN(circle.value) ||circle.value<=0){
            alert("请输入有效的绝对位置值！");
            return;
        }

        if((isNaN(repeat.value) ||repeat.value<=0)){
            alert("请输入有效的重复值！");
            return;
        }


        fetch('/testIceMotorTaskRepeat', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                action:actionname,
                motorid:motorid,
                speed:Math.max(Number(speed),Number(speedconstant.value)),
                repeat:repeat.value,
                target:circle.value
            })
        })
        .then(response => response.json())
        .then(data => {
             addMessage(``+data.message);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}







function pauseIceMotor() {
        var motorid = getSelectedValue("icemotor_name");
        console.log("motorid",motorid)

        fetch('/pauseIceMotor', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                 motorid:motorid
            })
        })
        .then(response => response.json())
        .then(data => {
             addMessage(``+data.message);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}


function go_sk_pos() {
        fetch('/test_sk_action', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                action:"test_sk_gopos",
                repeat:1
            })
        })
        .then(response => response.json())
        .then(data => {
             addMessage(``+data.message);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}


function runFeederTask() {
        var feederpotnum = getSelectedValue("feederpotnum");
        if(feederpotnum == "" || isNaN(feederpotnum)){
            addMessage("请选择锅号");
            return;
        }

        var codiment = getSelectedValue("codiment");
        if(codiment == ""){
            addMessage("请选择料瓶");
            return;
        }

        var pickupVol = document.getElementById("tastpickupvol");
        if(pickupVol.value == "" || isNaN(pickupVol.value) || parseInt(pickupVol.value)<=0){
            addMessage("请输入要取的液体容量(ml)");
            alert("请输入要取的液体容量!");
            return;
        }

        console.log('current params is :',pickupVol.value,feederpotnum,codiment)
        fetch('/runFeederTask', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                pickupvol:pickupVol.value,
                potnum:feederpotnum,
                codiment:codiment
            })
        })
        .then(response => response.json())
        .then(data => {
             addMessage(``+data.message);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}

function test_hotboard(cmd) {
        var heatpower=document.getElementById("heater_power")
        var potnum = getSelectedValue("heaterpotnum")
        console.log("heaterpotnum is :"+potnum)
        fetch('/test_hotboard', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                cmd:cmd,
                power:heatpower.value,
                potnum:potnum
            })
        })
        .then(response => response.json())
        .then(data => {
             addMessage(``+data.message);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}


function test_hotboard_func(cmd) {
        var potnum = getSelectedValue("heaterpotnum")
        console.log("heaterpotnum is :"+potnum)
        fetch('/test_hotboard_func', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                cmd:cmd,
                potnum:potnum
            })
        })
        .then(response => response.json())
        .then(data => {
             addMessage(``+data.message);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}


function repeat_sk_action() {
        var repeat = document.getElementById("ice_sk_taskrepeat");
        if((isNaN(repeat.value) ||repeat.value<=0)){
            alert("请输入有效的重复值！");
            return;
        }
        console.log("repeatnums:"+repeat.value)

        fetch('/test_sk_action', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                 repeat:repeat.value,
                 action:"test_sk_repeat"
            })
        })
        .then(response => response.json())
        .then(data => {
             addMessage(``+data.message);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}




function pauseIceMotorByid() {
        var motorid = getSelectedValue("icemotor_name");

        fetch('/pauseIceMotor', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                 motorid:motorid
            })
        })
        .then(response => response.json())
        .then(data => {
             addMessage(``+data.message);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}



function runIceMotor() {
      
       var motorid = getSelectedValue("icemotor_name");
       console.log("current motorid is:"+motorid)

       var speed = getSelectedValue("speed");

        var circle = document.getElementById("circleice_valabs");
        console.log("选中圈数值是:", circle.value);

        if(circle.value == "" || isNaN(circle.value)){
            alert("请输入有效的绝对位置值！");
            return;
        }

        if(circle.value>8){
            alert("绝对位置值不合法！");
            return;
        }

       
        fetch('/runIceMotor', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
                motorid: motorid,
                circle: circle.value,
                speed: speed
            })
        })
        .then(response => response.json())
        .then(data => {
             addMessage(`${data.message}`);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}




function getSelectedValue(name) {
    const box = document.getElementById(name);
    console.log("getSelectedValue ,reading value is:"+box.dataset.value)
    return box.dataset.value;
}

function setSpeed(el,speedvalue){
    const box = document.getElementById("speed");
    box.dataset.value = speedvalue;
    console.log("setting speed value"+speedvalue);

    document.querySelectorAll('.speed_circle').forEach(item => {
        item.classList.remove('speed_selected');
    });

    el.classList.add('speed_selected');
    //updateSpeed(parseInt(speedvalue))
}


function setIceMotor(el,value){
    const box = document.getElementById("icemotor");
    box.dataset.value = value;
    console.log("setting icemotor value:"+value);
    console.log("原始值:", JSON.stringify(value));
    console.log("数据值:", JSON.stringify(box.dataset.value));

    document.querySelectorAll('.ice_circle').forEach(item => {
        item.classList.remove('ice_selected');
    });

    el.classList.add('ice_selected');
    //updateSpeed(parseInt(speedvalue))
}


function setIceMotorName(el,value){
    const box = document.getElementById("icemotor_name");
    box.dataset.value = value;
    console.log("setting icemotor value:"+value);
    console.log("原始值:", JSON.stringify(value));
    console.log("数据值:", JSON.stringify(box.dataset.value));

    document.querySelectorAll('.ice_circle_name').forEach(item => {
        item.classList.remove('ice_name_selected');
    });

    el.classList.add('ice_name_selected');
    //updateSpeed(parseInt(speedvalue))
}

function setPotnum(el,potnum){
    const box = document.getElementById("potnum");
    box.dataset.value = potnum;
    console.log("setting potnum value"+potnum);

    document.querySelectorAll('.potnum_circle').forEach(item => {
        item.classList.remove('potnum_selected');
    });

    el.classList.add('potnum_selected');
}

function setFdPotnum(el,potnum){
    const box = document.getElementById("feederpotnum");
    box.dataset.value = potnum;
    console.log("setting potnum value"+potnum);

    document.querySelectorAll('.fd_potnum_circle').forEach(item => {
        item.classList.remove('fd_potnum_selected');
    });

    el.classList.add('fd_potnum_selected');
}

function setCodiment(el,codiment){
    const box = document.getElementById("codiment");
    box.dataset.value = codiment;
    console.log("setting codimentvalue value"+codiment);

    document.querySelectorAll('.codiment_circle').forEach(item => {
        item.classList.remove('codiment_selected');
    });

    el.classList.add('codiment_selected');
}

function setHeaterPotnum(el,potnum){
    const box = document.getElementById("heaterpotnum");
    box.dataset.value = potnum;
    console.log("setting heaterpotnum value"+potnum);

    document.querySelectorAll('.heaterpot_circle').forEach(item => {
        item.classList.remove('heaterpot_selected');
    });

    el.classList.add('heaterpot_selected');
}

function updateSpeed(speedval) {
     // 获取 select 元素
        fetch('/dynamicSpeed', {
            method: 'POST', 
            headers: {
                'Content-Type': 'application/json'  
            },
            body: JSON.stringify({
               speed:speedval
            })
        })
        .then(response => response.json())
        .then(data => {
              addMessage(``+data.message);  // 将收到的消息保存并显示
        })
        .catch(error => {
            console.error('Error:', error);
            addMessage("Error starting motor.");
        });
}


//初始化速度 
document.addEventListener("DOMContentLoaded", () => {
    const fifth = document.querySelectorAll('.speed_circle')[4];
    
    if (fifth) {
        setSpeed(fifth, fifth.innerText.trim());
    }

    const firstel = document.querySelector('.potnum_circle'); //  就是第一个

    if (firstel) {
        setPotnum(firstel, firstel.innerText.trim());
    }

    const firstice = document.querySelector('.ice_circle'); //  就是第一个
    if (firstice) {
        setIceMotor(firstice, firstice.innerText.trim());
    }

    const firsticename = document.querySelector('.ice_circle_name'); //  就是第一个
    if (firsticename) {
        setIceMotorName(firsticename, "0");
    }

    const heaterpotnum = document.querySelector('.heaterpot_circle'); //  就是第一个
    if (heaterpotnum) {
        setHeaterPotnum(heaterpotnum,heaterpotnum.innerText.trim());
    }

    const fdpotnum = document.querySelector('.fd_potnum_circle'); //  就是第一个
    if (fdpotnum) {
        setFdPotnum(fdpotnum,fdpotnum.innerText.trim());
    }

    const codiment = document.querySelector('.codiment_circle'); //  就是第一个
    if (codiment) {
        setCodiment(codiment,'water');
    }



});
//转换为具体电机和方向
function getMotorInfo(potnum, directionstr){
     if(potnum == 1){
        if(directionstr == "up"){
            return { motor: 1, direction: 1 };
        }else if(directionstr == "down"){
            return { motor: 1, direction: -1 };
        }else if(directionstr == "left"){
            return { motor: 2, direction: 1 };
        }else if(directionstr == "right"){
            return { motor: 2, direction: -1 };
        }
    }else if(potnum == 2){
        if(directionstr == "up"){
            return { motor: 3, direction: -1 };
        }else if(directionstr == "down"){
            return { motor: 3, direction: 1 };
        }else if(directionstr == "left"){
            return { motor: 4, direction: 1 };
        }else if(directionstr == "right"){
            return { motor: 4, direction: -1 };
        }
    }
    return null
}


function showTab(tabNumber, buttonElement) {
  // 隐藏所有内容
  document.querySelectorAll('.tab-content').forEach(c => c.style.display = 'none');
  // 移除所有按钮 active 样式
  document.querySelectorAll('.tab-buttons button').forEach(b => b.classList.remove('active'));
  // 显示选中内容
  document.getElementById('tab' + tabNumber).style.display = 'block';
  // 高亮选中按钮
  buttonElement.classList.add('active');

    // ============================
    // 轨迹页面特殊处理
    // ============================
    if(tabNumber === 2){

        if(window.trajectory){

            trajectory.resize();

        }

    }



}



const potCommands = {
    1: [],
    2: []
};


function updatePotCommand(potid, info) {

    let el = null;

    if (potid == 1) {
        el = document.getElementById("pot1_cmdshow");
    } else if (potid == 2) {
        el = document.getElementById("pot2_cmdshow");
    }

    if (!el) return;


    // 保存历史
    potCommands[potid].push(info);

    el.style.display = "block";

    // 默认只显示最后一条
    el.innerHTML = potCommands[potid]
        .map(v => "正在执行命令:" + v)
        .join("<br>");


    // 如果没有展开，只显示最后一条
    if (!el.classList.contains("expand")) {

        el.innerHTML =
            "正在执行命令:" +
            potCommands[potid][potCommands[potid].length - 1];
    }


    el.scrollTop = el.scrollHeight;
}

function clearPotCmd() {
    // 清空命令历史
    potCommands[1] = [];
    potCommands[2] = [];

    // 清空 pot1 显示
    const pot1 = document.getElementById("pot1_cmdshow");
    if (pot1) {
        pot1.innerHTML = "";
        pot1.style.display = "none";
    }

    // 清空 pot2 显示
    const pot2 = document.getElementById("pot2_cmdshow");
    if (pot2) {
        pot2.innerHTML = "";
        pot2.style.display = "none";
    }
}

function clearPotCmdTop(pot){
   if(pot==1){
        potCommands[1] = [];
        // 清空 pot1 显示
        const pot1 = document.getElementById("pot1_cmdshow");
        if (pot1) {
            pot1.innerHTML = "";
            pot1.style.display = "none";
        }
   }else{
        potCommands[2] = [];
        // 清空 pot2 显示
        const pot2 = document.getElementById("pot2_cmdshow");
        if (pot2) {
            pot2.innerHTML = "";
            pot2.style.display = "none";
        }
   }
}



function clearStatusHistory() {
    messageHistory = [];
    displayMessageHistory();
}


function clearTrajectory(){

    if(window.trajectory){

        trajectory.clear();
        clearPotCmd()

    }

}


function initCommandPanel(){
    console.log("初始化命令面板...")
    document.querySelectorAll(".cmd_col")
    .forEach(el=>{

        el.addEventListener("click",()=>{

            const potid =
                el.id === "pot1_cmdshow" ? 1 : 2;


            el.classList.toggle("expand");


            if(el.classList.contains("expand")){

                el.innerHTML =
                    potCommands[potid]
                    .map(v=>"正在执行命令:"+v)
                    .join("<br>");

            }else{

                if(potCommands[potid].length){

                    el.innerHTML =
                        "正在执行命令:"+
                        potCommands[potid]
                        [potCommands[potid].length-1];

                }
            }


            el.scrollTop = el.scrollHeight;

        });

    });

}


window.addEventListener("load", updateHeaderSpace);
window.addEventListener("resize", updateHeaderSpace);

function updateHeaderSpace() {
    const header = document.querySelector(".connect_outframe");
    document.body.style.paddingTop = header.offsetHeight + "px";
}


window.addEventListener('pywebviewready', function () {
    document.querySelectorAll('.webview-only').forEach(function (el) {
        el.style.display = 'block';
    });
});


//针对webview的滚动修复
// 针对 WebView 的 Tab 横向拖动滚动修复
(function () {

    let isDown = false;
    let startX = 0;
    let startScrollLeft = 0;
    let currentContainer = null;

    document.addEventListener('mousedown', event => {

        const container = event.target.closest('.tab-buttons');

        if (!container || event.button !== 0) return;

        isDown = true;
        currentContainer = container;

        startX = event.clientX;
        startScrollLeft = container.scrollLeft;

        event.preventDefault();
    });

    document.addEventListener('mousemove', event => {

        if (!isDown || !currentContainer) return;

        const distance = event.clientX - startX;

        currentContainer.scrollLeft =
            startScrollLeft - distance;
    });

    document.addEventListener('mouseup', () => {
        isDown = false;
        currentContainer = null;
    });

})();


// 初始化当前激活的 Tab
function initActiveTab() {
    console.log("初始化活动Tab页")
    const activeBtn = document.querySelector('.tab-buttons button.active');

    if (!activeBtn) return;

    // 从 onclick 中提取 Tab ID，例如 showTab(7, this)
    const match = activeBtn.getAttribute('onclick').match(/showTab\((\d+)/);

    if (!match) return;

    const tabId = match[1];

    // 隐藏所有 Tab 内容
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.style.display = 'none';
    });

    // 显示当前激活的 Tab 内容
    const activeTab = document.getElementById(`tab${tabId}`);

    if (activeTab) {
        activeTab.style.display = 'block';
    }
}