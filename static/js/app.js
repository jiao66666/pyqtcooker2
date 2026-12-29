import { createApp } from 'vue';
import { RadioSelect } from './components/RadioSelect.js'
import { FeedbackDisplay } from './components/FeedbackDisplay.js';
import { JiaoButton } from './components/JiaoButton.js';
import { StatusTag } from './components/StatusTag.js';
import { Toast } from './components/Toast.js';
import { JiaoInput } from './components/JiaoInput.js';
import { JiaoSelect } from './components/JiaoSelect.js';

export function createRootApp({
    systemModule,
    flavorModule,
    iceModule,
    potModule,
    testModule
}) {

    const vueApp = createApp({

        data() {
            return {
                pot: potModule.data,
                flavor: flavorModule.data,
                ice: iceModule.data,
                system:systemModule.data
            };
        },

        methods: {
            ...potModule.methods,
            ...flavorModule.methods,
            ...iceModule.methods,
            ...systemModule.methods,
            ...testModule.methods
        }

    });

    vueApp.config.compilerOptions.delimiters = ['${', '}'];


    // 注册组件
    const components = [
         RadioSelect,
         FeedbackDisplay,
         JiaoButton,
         StatusTag,
         Toast,
         JiaoInput,
         JiaoSelect
    ];

    components.forEach(component => {
        vueApp.component(component.name, component);
    });

    const vm = vueApp.mount('#app');

    return vm;
}