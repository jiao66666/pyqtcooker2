import { createApp } from 'vue';

export function createRootApp({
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
                ice: iceModule.data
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

    // 关键：获取真正的 Vue 组件实例代理
    const vm = vueApp.mount('#app');

    return vm;
}