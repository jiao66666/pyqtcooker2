
export const RadioSelect = {
    name: 'radio-select',

    props: {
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
        <div class="radio-select">
            <div
                v-for="(title, index) in titles"
                :key="index"
                class="radio-option"
                :class="{ active: modelValue === values[index] }"
                @click="select(values[index])"
            >
                <span class="radio-circle">
                    <span
                        v-if="modelValue === values[index]"
                        class="radio-dot"
                    ></span>
                </span>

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
