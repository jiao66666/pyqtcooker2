
export const RadioSelect = {
    name: 'radio-select',

    props: {
        hint:{
            type:String,
            required:false,
            default:null
        },
        titles: {
            type: Array,
            required: true
        },
        values: {
            type: Array,
            required: true
        },
        modelValue: {
            default: null
        }
    },

    emits: ['update:modelValue'],

    template: `
        <div class="radio_select">
            <div v-if="hint!=null" class="radio_hint">
               \${hint}:
            </div>
            <div
                v-for="(title, index) in titles"
                :key="index"
                class="radio_option"
                :class="{ radio_selected: modelValue === values[index] }"
                @click="select(values[index])"
            >
                <span>\${ title }</span>
            </div>
        </div>
    `,

    methods: {
        select(value) {
            console.log("current selected value:"+value)
            this.$emit('update:modelValue', value);
        }
    }
};
