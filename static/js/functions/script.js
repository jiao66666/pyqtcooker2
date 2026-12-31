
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

/*
window.addEventListener("load", updateHeaderSpace);
window.addEventListener("resize", updateHeaderSpace);

function updateHeaderSpace() {
    const header = document.querySelector(".connect_outframe");
    document.body.style.paddingTop = header.offsetHeight + "px";
}

function updateHeaderSpace() {
    const header = document.querySelector(".topfixed_con");

    if (!header) return;

    document.body.style.paddingTop =
        header.getBoundingClientRect().height + "px";
}

window.addEventListener("load", updateHeaderSpace);
window.addEventListener("resize", updateHeaderSpace);

const header = document.querySelector(".topfixed_con");

if (header) {
    new ResizeObserver(updateHeaderSpace).observe(header);
}
*/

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