export const StatusTag = {
    name: 'status-tag',

    props: {
        title: {
            type: String,
            default: ''
        },

        type: {
            type: String,
            default: 'default'
        }
    },

    template: `
        <div
            class="status-tag"
            :class="'status-tag-' + type"
        >
            \${ title }
        </div>
    `
};