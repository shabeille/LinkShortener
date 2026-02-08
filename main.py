import socket
import json
from string import Template
import argparse
from pathlib import Path
from time import time

redirect_template = Template('''
HTTP/1.1 308 Permanent Redirect
Location: $url

''')


class ServerSocket:
    def __init__(self, port, redirect_lookups_path: str|Path):
        """
        Initialises the server socket and makes it start listening to the port
        :param port: The port on which it listens
        :param redirect_lookups_path: The path to the json file with the lookups
        """
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.bind(('', port))
        self.socket.listen(5)

        self.lookups_path = redirect_lookups_path
        self.__lookups = None

        self.update_lookups()
        self.connection = None

    def __del__(self):
        self.socket.close()
        if self.connection is socket:
            self.connection.close()

    def wait_to_redirect(self):
        try:
            self.connection, addr = self.socket.accept()

            print('Got connection from', addr)
            msg = self.connection.recv(4096).decode('ASCII').split(' ')

            method_type, path = msg[:2]

            if method_type == 'GET':
                redirect_url = self.__lookups[path]
                self.connection.send(redirect_template.substitute(url=redirect_url).encode('ASCII'))

        except Exception as e:
            print(e)
        finally:
            self.connection.close()

    def update_lookups(self, new_path: None|str|Path = None):
        if new_path is not None:
            self.lookups_path = new_path

        if not Path(self.lookups_path).exists():
            open(self.lookups_path, 'a').write('{}') # cpython should automatically close it

        with open(self.lookups_path) as file:
            self.__lookups = json.loads(file.read())

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('port', type=int, help='The port on which the server will listen')
    parser.add_argument('-t', '--time', type=float, help='Time (seconds) before refreshing lookups dictionary on server')
    args = parser.parse_args()

    refresh_time = 600 if args.time is None else args.time

    # Create a socket object
    server_socket = ServerSocket(args.port, 'lookups.json')
    print('Server is listening')

    last_update = time()

    while True:
        server_socket.wait_to_redirect()

        if time() - last_update > refresh_time:
            server_socket.update_lookups()
            last_update = time()


if __name__ == '__main__':
    main()

