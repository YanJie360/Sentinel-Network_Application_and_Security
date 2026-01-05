import sys
import socket
import select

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
    client_socket.send(b"Welcome to Weather server! Please enter a city name:\n")

    city = client_socket.recv(1024).decode().strip()
    if not city:
        print("Client disconnected.")
        return

    if city in weather_data:
        weather_info = weather_data[city]
        response = f"Weather information for {city}:\n{format_weather_info(weather_info)}"
    else:
        response = "City not found. Please try again.\n"

    client_socket.send(response.encode())
    client_socket.close()

def start_server():
    server_socket = socket.socket()
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((HOST, PORT))
    server_socket.listen()
    print(f"Server is listening on {HOST}:{PORT}")

    socket_list = [server_socket]
    clients = {}  # Map socket -> address

    while True:
        read_sockets, _, _ = select.select(socket_list, [], [])
        
        for notified_socket in read_sockets:
            if notified_socket == server_socket:
                client_socket, addr = server_socket.accept()
                print(f"Accepted connection from {addr}")
                socket_list.append(client_socket)
                clients[client_socket] = addr
                client_socket.send(b"Welcome to Weather server! Please enter a city name:\n")
            else:
                try:
                    data = notified_socket.recv(1024)
                    if not data:
                        # Client disconnected
                        print(f"Client {clients[notified_socket]} disconnected.")
                        socket_list.remove(notified_socket)
                        del clients[notified_socket]
                        notified_socket.close()
                        continue

                    city = data.decode().strip()
                    if city == "":
                        notified_socket.send(b"No city entered. Please try again:\n")
                    elif city in weather_data:
                        weather_info = weather_data[city]
                        response = f"Weather information for {city}:\n{format_weather_info(weather_info)}"
                        notified_socket.send(response.encode())
                    else:
                        notified_socket.send(b"City not found. Please try again:\n")

                except Exception as e:
                    print(f"Error with client {clients[notified_socket]}: {e}")
                    socket_list.remove(notified_socket)
                    del clients[notified_socket]
                    notified_socket.close()

if __name__ == '__main__':
    start_server()