
def ros_msg_to_dict(msg):
    dic = {}
    for field in msg.get_fields_and_field_types():
        value = getattr(msg, field)

        dic[field] = value

    return dic
