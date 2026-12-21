
class WebEventHandler:
    """
    系统事件与 WebSocket 前端之间的消息转发
    """

    def __init__(self, bus, websocket):
        self.bus = bus
        self.websocket = websocket

    def register(self):

        self.bus.subscribe(
            "ICE_RECOVERY_REQUIRED",
            self.handle_ice_recovery
        )

        self.bus.subscribe(
            "ICE_STORAGE_UPDATED",
            self.handle_ice_storage_update
        )

        self.bus.subscribe(
            "THERMAL_DATA",
            self.handle_thermal_data
        )

        self.bus.subscribe(
            "SYSTEM_MESSAGE",
            self.handle_system_message
        )

    def handle_ice_recovery(self, data):
        self.websocket.send([{
            "type": "ice_recovery_required",
            "info": data
        }])

    def handle_ice_storage_update(self, data):
        self.websocket.send([{
            "type": "ice_storage_status_updated",
            "info": data
        }])

    def handle_thermal_data(self, data):
        self.websocket.send([{
            "type": "thermal_data",
            "info": data
        }])

    def handle_system_message(self, data):
        self.websocket.send([{
            "type": "system_message",
            "info": data
        }])
