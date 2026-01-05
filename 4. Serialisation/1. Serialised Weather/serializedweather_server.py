import socket
import logging
import traceback
import json

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

weather_data = {
    "London": {"temperature": 18, "humidity": 60, "description": "Partly cloudy"},
    "Paris": {"temperature": 22, "humidity": 55, "description": "Sunny"},
    "New York": {"temperature": 20, "humidity": 70, "description": "Cloudy"},
    "Tokyo": {"temperature": 25, "humidity": 80, "description": "Rainy"}
}

HOST = 'localhost'
PORT = 4000

def handle_client(client_socket):
    try:
        while True:
            # Receive JSON message from client
            message = client_socket.recv(1024).decode().strip()
            if not message:
                # Client disconnected
                break
            
            # Parse JSON request
            request_data = json.loads(message)
            
            # Check for quit command
            if request_data.get("request") == "quit":
                break
            
            if request_data.get("request") != "weather":
                response = {"result": "unsupported_request"}
            else:
                city = request_data.get("city")
                if city in weather_data:
                    weather_info = weather_data[city]
                    response = {
                        "result": "success",
                        "city": city,
                        "temperature": weather_info["temperature"],
                        "humidity": weather_info["humidity"],
                        "description": weather_info["description"]
                    }
                else:
                    # City not found
                    response = {
                        "result": "unknown_city",
                        "city": city
                    }
            
            # Send JSON response
            client_socket.send(json.dumps(response).encode())
        
    # Invalid JSON format
    except json.JSONDecodeError:
        response = {"result": "unsupported_request"}
        client_socket.send(json.dumps(response).encode())
    
    except Exception as e:
        logging.error("Error handling request: %s", e)
        logging.error(traceback.format_exc())
    
    finally:
        client_socket.close()

def start_server():
    server_socket = socket.socket()
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((HOST, PORT))
    server_socket.listen()
    logging.info(f"Server is listening on {HOST}:{PORT}")

    while True:
        client_socket, address = server_socket.accept()
        print(f"Connected to client: {address}")
        try:
            handle_client(client_socket)
        except Exception as e:
            logging.error("Error handling request: %s", e)
            logging.error(traceback.format_exc())
    
if __name__ == '__main__':
    start_server()