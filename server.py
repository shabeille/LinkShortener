import socket
import json
from pathlib import Path
from string import Template

REDIRECT_TEMPLATE = Template('''
HTTP/1.1 308 Permanent Redirect
Location: $url

''')

class ServerSocket:
    def __init__(self, port, redirect_lookups_path: str|Path, backlog: int):
        """
        Initialises the server socket and makes it start listening to the port
        :param port: The port on which it listens
        :param redirect_lookups_path: The path to the json file with the lookups
        :param backlog: The backlog for the http listener
        """
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.bind(('', port))
        self.socket.listen(backlog)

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

            method_type, path = msg[:2] # yes, this extremely raw way of handling http is quite iffy
            # however given how this http server only has to handle only GET requests, this is completely fine (i think)
            # (it's probably not fine :3)

            if method_type == 'GET':
                redirect_url = self.__lookups[path]
                self.connection.send(REDIRECT_TEMPLATE.substitute(url=redirect_url).encode('ASCII'))

        except Exception as e:
            print(e)
        finally:
            self.connection.close()

    def update_lookups(self, new_path: None|str|Path = None):
        if new_path is not None:
            self.lookups_path = new_path

        if not Path(self.lookups_path).exists():
            with open(self.lookups_path, 'a') as file:
                file.write('{}')

        with open(self.lookups_path) as file:
            self.__lookups = json.loads(file.read())