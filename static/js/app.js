import { createApp } from 'vue';
import { RadioSelect } from './components/RadioSelect.js'
import { FeedbackDisplay } from './components/FeedbackDisplay.js';
import { JiaoButton } from './components/JiaoButton.js';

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
            ...iceModule.methods
        }

    });

    vueApp.config.compilerOptions.delimiters = ['${', '}'];


    // 注册组件
    const components = [
         RadioSelect,
         FeedbackDisplay,
         JiaoButton
    ];

    components.forEach(component => {
        vueApp.component(component.name, component);
    });

    const vm = vueApp.mount('#app');

    return vm;
}