import { createRootApp } from './app.js';

import { flavorModule } from './modules/flavor_module.js';
import { iceModule } from './modules/ice_module.js';
import { potModule } from './modules/pot_module.js';
import { systemModule } from './modules/system_module.js';
import { testModule } from './modules/test_module.js';

import { startWebSocket } from './services/websocket.js';

// 创建 Vue 实例
const app = createRootApp({
    systemModule,
    flavorModule,
    iceModule,
    potModule,
    testModule
});

// 暴露给 HTML 内联事件使用
window.app = app;

window.addEventListener('load', () => {
    startWebSocket(app);
    initCommandPanel();
    initActiveTab();
});