
export const FeedbackDisplay = {
    name: 'feedback-display',

    props: {
        motor: {
            type: Object,
            required: true
        }
    },

    template: `
        <div class="fb_display">
            <div class="fb_display_col_container">

                <div class="fb_display_col">
                    <div class="fb_display_row">
                        <label>1号锅翻转电机:</label>
                        <div>\${ motor.motor1_flip }</div>
                    </div>

                    <div class="fb_display_row">
                        <label>1号锅水平电机:</label>
                        <div>\${ motor.motor1_level }</div>
                    </div>

                    <div class="fb_display_row">
                        <label>冰柜x电机:</label>
                        <div>\${ motor.icemotor_x }</div>
                    </div>

                    <div class="fb_display_row">
                        <label>冰柜z电机:</label>
                        <div>\${ motor.icemotor_z }</div>
                    </div>

                    <div class="fb_display_row">
                        <label>磁铁旋钮:</label>
                        <div>\${ motor.icemotor_spin }</div>
                    </div>
                </div>

                <div class="fb_display_col">
                    <div class="fb_display_row">
                        <label>2号锅翻转电机:</label>
                        <div>\${ motor.motor2_flip }</div>
                    </div>

                    <div class="fb_display_row">
                        <label>2号锅水平电机:</label>
                        <div>\${ motor.motor2_level }</div>
                    </div>

                    <div class="fb_display_row">
                        <label>冰柜y电机:</label>
                        <div>\${ motor.icemotor_y }</div>
                    </div>

                    <div class="fb_display_row">
                        <label>冰柜门电机:</label>
                        <div>\${ motor.icemotor_door }</div>
                    </div>
                </div>

            </div>
        </div>
    `
}
