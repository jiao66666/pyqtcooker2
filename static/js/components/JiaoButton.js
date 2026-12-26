export const JiaoButton = {
    name: 'jiao-button',
    inheritAttrs: false,
    props: {
        size: {
            type: String,
            default: 'normal'
        },

        type: {
            type: String,
            default: 'default'
        },

        classname: {
            type: String,
            default: ''
        },

        disabled: {
            type: Boolean,
            default: false
        },

        block: {
            type: Boolean,
            default: false
        }
    },

    emits: ['click'],

    template: `
        <button
            class="jiao-button"
            :class="[
                'jiao-button-' + size,
                'jiao-button-' + type,
                classname,
                {
                    'is-block': block
                }
            ]"
            :disabled="disabled"
            v-bind="$attrs"
            @click="$emit('click', $event)"
        >
            <slot></slot>
        </button>
    `
}