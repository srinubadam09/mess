import paho.mqtt.client as mqtt
import json
import datetime

def start_mqtt_client():
    from app import db, Attendance, SpecialItem

    BROKER = "broker.hivemq.com"
    PORT = 1883
    TOPIC_ENTRANCE = "mess/entrance"
    TOPIC_SPECIAL = "mess/special_item"

    def on_connect(client, userdata, flags, rc):
        if rc == 0:
            print("MQTT connected")
            client.subscribe([(TOPIC_ENTRANCE, 0), (TOPIC_SPECIAL, 0)])
        else:
            print("MQTT failed to connect", rc)

    def on_message(client, userdata, msg):
        topic = msg.topic
        payload = msg.payload.decode()
        try:
            data = json.loads(payload)
            student_id = data.get("student_id")
            if topic == TOPIC_ENTRANCE:
                meal = data.get("meal")
                handle_entrance(student_id, meal)
            elif topic == TOPIC_SPECIAL:
                item_name = data.get("item_name")
                handle_special_item(student_id, item_name)
        except:
            pass

    def handle_entrance(student_id, meal):
        now = datetime.datetime.now()
        attendance = Attendance(student_id=student_id, meal=meal, entry_time=now, inside_status=True)
        db.session.add(attendance)
        db.session.commit()
        print(f"{student_id} entered {meal}")

    def handle_special_item(student_id, item_name):
        today = datetime.datetime.now().date()
        existing = SpecialItem.query.filter(
            SpecialItem.student_id==student_id,
            SpecialItem.item_name==item_name,
            db.func.date(SpecialItem.taken_time)==today
        ).first()
        if existing:
            print(f"{student_id} already took {item_name}")
            return
        special = SpecialItem(student_id=student_id, item_name=item_name, taken_time=datetime.datetime.now())
        db.session.add(special)
        db.session.commit()
        print(f"{student_id} took {item_name}")

    client = mqtt.Client()
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(BROKER, PORT, 60)
    client.loop_start()
