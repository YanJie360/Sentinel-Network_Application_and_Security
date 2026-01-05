import socket
import json

HOST = 'localhost'
PORT = 4000

def get_weather_info():
    # Connect to server once
    client_socket = socket.socket()
    client_socket.connect((HOST, PORT))
    
    try:
        while True:
            city = input("Enter the name of a city (or 'quit' to exit): ")
            
            # Check for quit command
            if city.lower() == 'quit':
                # Send quit request to server
                quit_request = {"request": "quit"}
                client_socket.send(json.dumps(quit_request).encode())
                break
            
            # Create JSON request
            request = {
                "request": "weather",
                "city": city
            }
            
            # Send request
            client_socket.send(json.dumps(request).encode())
            
            # Receive and parse JSON response
            response = client_socket.recv(1024).decode()
            response_data = json.loads(response)
            
            # Format output based on response
            if response_data["result"] == "success":
                city_name = response_data["city"]
                temperature = response_data["temperature"]
                humidity = response_data["humidity"]
                description = response_data["description"]
                
                print(f"== Weather information for {city_name} ==")
                print(f"Temperature: {temperature}°C")
                print(f"Humidity: {humidity}%")
                print(f"Description: {description}")
            
            elif response_data["result"] == "unknown_city":
                city_name = response_data["city"]
                print(f"** Server has no data on {city_name} **")
            
            elif response_data["result"] == "unsupported_request":
                print("** Error: Unsupported request **")
            
            else:  # other errors
                print("** Error: Unknown response **")
            
            print()  # Add blank line for readability
    
    finally:
        client_socket.close()

if __name__ == '__main__':
    get_weather_info()