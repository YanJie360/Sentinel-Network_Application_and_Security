import socket
import logging
import traceback
import os
import json

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

HOST = 'localhost'
PORT = 4000

def format_weather_info(weather_info):
    return f"Temperature: {weather_info['temperature']}°C\nHumidity: {weather_info['humidity']}%\nDescription: {weather_info['description']}"

def load_weather_data(city):
    filename = f"{city.replace(' ', '_')}.json"
    if os.path.exists(filename):
        with open(filename, 'r') as file:
            data = json.load(file)
            return data.get(city)

def handle_client(client_socket):
    city = client_socket.recv(20).decode().strip().lower()
    if not city:
        # Client disconnected
        return
    
    weather_info = load_weather_data(city.lower())
    if weather_info:
        response = f"Weather information for {city}:\n{format_weather_info(weather_info)}\n"
    else:
        response = "City not found"
    client_socket.send(response.encode())
    client_socket.close()

def start_server():
    server_socket = socket.socket()
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((HOST, PORT))
    server_socket.listen()
    logging.info(f"Server is listening on {HOST}:{PORT}")

    while True:
        client_socket, address = server_socket.accept()
        logging.info(f"Connected to client: {address}")
        try:
            handle_client(client_socket)
        except Exception as e:
            logging.error("Error handling request: %s", e)
            logging.error(traceback.format_exc())
    
if __name__ == '__main__':
    start_server()
