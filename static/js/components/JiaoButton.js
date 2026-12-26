export const JiaoButton = {
    name: 'jiao-button',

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
            @click="$emit('click', $event)"
        >
            <slot></slot>
        </button>
    `
}