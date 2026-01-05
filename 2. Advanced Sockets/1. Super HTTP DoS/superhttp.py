import socket
import os
import json
import logging
import mimetypes
import traceback
from urllib.parse import unquote_plus

# Setup logging
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(levelname%s - %(message)s')


def load_config():
    default_config = {
        "host": "localhost",
        "port": 8005,
        "static_files_dir": "www",
        "upload_dir": "uploads",
        "max_request_size": 1048576,  # 1 MB
    }
    return default_config


config = load_config()


def handle_request(client_socket):
    # Set a 10-second timeout for reading from the client socket
    client_socket.settimeout(10)
    try:
        request = client_socket.recv(config['max_request_size']).decode()
        if not request:
            raise ConnectionResetError()

        headers, body = request.split('\r\n\r\n', 1)
        first_line = headers.split('\r\n')[0]
        method, path, _ = first_line.split()
        path = unquote_plus(path.split('?')[0])

        logging.info("Request: %s %s", method, path)

        if method == 'POST' and path == '/upload':
            handle_upload_userfile(client_socket, body)
        elif method == 'GET':
            if path == '/userfile.txt':
                serve_uploaded_file(client_socket)
            elif path == '/myuseragent':
                serve_user_agent(client_socket, headers)
            else:
                serve_static_files(client_socket, path)
        else:
            send_response(client_socket, '400 Bad Request',
                          '<h1>400 Bad Request</h1>')

        client_socket.shutdown(socket.SHUT_RDWR)
    except socket.timeout:
        logging.error("Client socket read timed out.")
        send_response(client_socket, '408 Request Timeout',
                      '<h1>408 Request Timeout</h1>')
    except Exception as e:
        logging.error("Error handling request: %s", e)
        logging.error(traceback.format_exc())
    finally:
        client_socket.close()


def serve_static_files(client_socket, path):
    # Default to index.html if the path is '/' or empty
    if path == '/' or path == '':
        path = '/index.html'

    file_path = os.path.join(config['static_files_dir'], path.strip('/'))
    if not os.path.isfile(file_path):
        send_response(client_socket, '404 Not Found',
                      '<h1>The file could not be found</h1>')
        return

    mime_type, _ = mimetypes.guess_type(file_path)
    with open(file_path, 'rb') as file:
        response_body = file.read()
    send_response(client_socket, '200 OK', response_body, mime_type)


def handle_upload_userfile(client_socket, body):
    file_path = os.path.join(config['upload_dir'], 'userfile.txt')
    with open(file_path, 'wb') as file:
        file.write(unquote_plus(body).encode())
        send_response(client_socket, '200 OK',
                      '<h1>File uploaded successfully</h1>')


def serve_uploaded_file(client_socket):
    file_path = os.path.join(config['upload_dir'], 'userfile.txt')
    if not os.path.isfile(file_path):
        send_response(client_socket, '404 Not Found',
                      '<h1>The file could not be found</h1>')
        return

    with open(file_path, 'rb') as file:
        response_body = file.read()
    send_response(client_socket, '200 OK', response_body, 'text/plain')


def serve_user_agent(client_socket, headers):
    user_agent = "Unknown"
    for line in headers.split('\r\n'):
        if line.lower().startswith('user-agent:'):
            user_agent = line.split(':', 1)[1].strip()
            break

    send_response(client_socket, '200 OK', user_agent, 'text/plain')


def send_response(client_socket, status, content, content_type='text/html'):
    length = len(content)
    headers = f"Content-Type: {content_type}\r\nContent-Length: {length}"
    response = f"HTTP/1.1 {status}\r\n{headers}\r\n\r\n"

    rsp = response.encode('latin-1')
    rsp += content if isinstance(content, bytes) else content.encode()
    client_socket.sendall(rsp)


def start_server():
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((config['host'], config['port']))
    server_socket.listen(5)
    logging.info("Server is running on http://%s:%d",
                 config['host'], config['port'])

    while True:
        try:
            client_socket, _ = server_socket.accept()
            handle_request(client_socket)
        except KeyboardInterrupt:
            break
        except Exception as e:
            logging.error("Error handling request: %s", e)
            logging.error(traceback.format_exc())

    server_socket.close()
    logging.info("Server has been stopped.")


if __name__ == '__main__':
    start_server()
