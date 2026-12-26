
export const JiaoInput = {
    name: 'jiao-input',

    props: {
        label: {
            type: String,
            default: ''
        },

        classname: {
            type: String,
            default: ''
        },

        layout: {
            type: String,
            default: 'column'
        },

        modelValue: {
            default: ''
        },

        id: {
            type: String,
            default: ''
        },

        placeholder: {
            type: String,
            default: ''
        },

        type: {
            type: String,
            default: 'text'
        }
    },

    emits: ['update:modelValue'],

    template: `
        <div
            class="jiao-input"
            :class="'layout-' + layout"
        >
            <label v-if="label" :for="id" class="input_tag">
                \${ label }
            </label>

            <input
                :id="id"
                :type="type"
                :class="classname"
                :value="modelValue"
                :placeholder="placeholder"
                @input="$emit('update:modelValue', $event.target.value)"
            />
        </div>
    `
};
