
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
            console.log("current value is:"+value)
            this.$emit('update:modelValue', value);
        },

        validateOptions() {
            if (this.titles.length !== this.values.length) {
                console.error(
                    'radio-select：titles 和 values 数量必须一致'
                );
            }
        }
    },

    watch: {
        titles() {
            this.validateOptions();
        },

        values() {
            this.validateOptions();
        }
    },

    created() {
        this.validateOptions();
    }
};
