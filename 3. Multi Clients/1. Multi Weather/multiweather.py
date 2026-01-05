import socket
import threading

weather_data = {
    "London": {"temperature": 18, "humidity": 60, "description": "Partly cloudy", "rainfallmm": 12},
    "Paris": {"temperature": 22, "humidity": 55, "description": "Sunny", "rainfallmm": 3},
    "New York": {"temperature": 20, "humidity": 70, "description": "Cloudy", "rainfallmm": 10},
    "Tokyo": {"temperature": 25, "humidity": 80, "description": "Rainy", "rainfallmm": 15},
    "Townsville": {"temperature": 30, "humidity": 90, "description": "Thunderstorms", "rainfallmm": 20},
}

HOST = 'localhost'
PORT = 4000


def format_weather_info(weather_info):
    return f"Temperature: {weather_info['temperature']}°C\nHumidity: {weather_info['humidity']}%\nDescription: {weather_info['description']}\nRainfall (mm): {weather_info['rainfallmm']}mm"


def handle_client(client_socket):
    client_socket.send(b"Welcome to Weather server!\n")

    city = client_socket.recv(1024).decode().strip()
    if not city:
        # Client disconnected
        return
    if city in weather_data:
        weather_info = weather_data[city]
        response = f"Weather information for {city}:\n{format_weather_info(weather_info)}"
    else:
        response = "City not found"
    client_socket.send(response.encode())
    client_socket.close()


def start_server():
    server_socket = socket.socket()
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((HOST, PORT))
    server_socket.listen()
    print(f"Server is listening on {HOST}:{PORT}")

    while True:
        client_socket, address = server_socket.accept()
        client_thread = threading.Thread(target=handle_client, args=(client_socket,))
        client_thread.start()
        print(f"Connected to client: {address}")


if __name__ == '__main__':
    start_server()
