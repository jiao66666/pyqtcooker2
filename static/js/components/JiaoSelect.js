
export const JiaoSelect = {
    name: 'jiao-select',

    props: {
        label: {
            type: String,
            default: ''
        },
        data: {
            type: Array,
            default: () => []
        },
        values: {
            type: Array,
            default: () => []
        },
        classname: {
            type: String,
            default: ''
        },
        modelValue: {
            default: null
        },
        id: {
            type: String,
            default: ''
        },
        layout: {
            type: String,
            default: 'inline'
        }
    },

    emits: ['update:modelValue'],

    template: `
        <div class="jiao-select" :class="'layout-' + layout">

            <label v-if="label" :for="id" class="select_tag">
                \${ label }
            </label>

            <select
                :id="id"
                :class="classname"
                :value="modelValue"
                @change="$emit('update:modelValue', $event.target.value)"
            >
                <option
                    v-for="(item, index) in data"
                    :key="index"
                    :value="values[index]"
                >
                    \${ item }
                </option>
            </select>

        </div>
    `
};
