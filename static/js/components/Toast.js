export const Toast = {
    name: 'toast',

    props: {
        message: {
            type: String,
            default: ''
        },

        type: {
            type: String,
            default: 'info'
        },

        visible: {
            type: Boolean,
            default: false
        }
    },

    template: `
        <div
            class="toast-message"
            :class="[
                'toast-' + type,
                { show: visible }
            ]"
        >
            \${ message }
        </div>
    `
};