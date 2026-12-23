const app = new Vue({
    el: "#app",
    delimiters: ['${', '}'],

    data: {
        pot: potModule.data,
        flavor: flavorModule.data,
        command: commandModule.data,
        ice: iceModule.data
    },

    methods: {
        ...potModule.methods,
        ...flavorModule.methods,
        ...commandModule.methods,
        ...iceModule.methods
    }
});