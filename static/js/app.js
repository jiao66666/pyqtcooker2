import { createApp } from 'vue';
import { RadioSelect } from './components/RadioSelect.js'
import { FeedbackDisplay } from './components/FeedbackDisplay.js';
import { JiaoButton } from './components/JiaoButton.js';
import { StatusTag } from './components/StatusTag.js';
import { Toast } from './components/Toast.js';
import { JiaoInput } from './components/JiaoInput.js';

export function createRootApp({
    systemModule,
    commandModule,
    flavorModule,
    iceModule,
    potModule
}) {

    const vueApp = createApp({

        data() {
            return {
                pot: potModule.data,
                flavor: flavorModule.data,
                command: commandModule.data,
                ice: iceModule.data,
                system:systemModule.data
            };
        },

        methods: {
            ...potModule.methods,
            ...flavorModule.methods,
            ...commandModule.methods,
            ...iceModule.methods,
            ...systemModule.methods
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
         JiaoInput
    ];

    components.forEach(component => {
        vueApp.component(component.name, component);
    });

    const vm = vueApp.mount('#app');

    return vm;
}