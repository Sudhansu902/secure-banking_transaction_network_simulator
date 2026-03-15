import base64

def encrypt_data(data):
    encoded = base64.b64encode(data.encode()).decode()
    return encoded

def decrypt_data(data):
    decoded = base64.b64decode(data.encode()).decode()
    return decoded