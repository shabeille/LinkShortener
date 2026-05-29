import socket
import json
from json import JSONDecoder, JSONDecodeError
from pathlib import Path
from string import Template

REDIRECT_TEMPLATE = Template(
    "HTTP/1.1 308 Permanent Redirect\r\n"
    "Location: $url\r\n"
    "Content-Length: 0\r\n"
    "\r\n"
)

class ServerSocket:
    def __init__(self, port, redirect_lookups_path: str|Path, backlog: int, timeout: float):
        """
        Initialises the server socket and makes it start listening to the port
        :param port: The port on which it listens
        :param redirect_lookups_path: The path to the json file with the lookups
        :param backlog: The backlog for the http listener
        :param timeout: Time before it gives up trying to connect
        """
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.bind(('', port))
        self.socket.settimeout(timeout)
        self.socket.listen(backlog)

        self.lookups_path = redirect_lookups_path
        self.__lookups = None

        if not self.update_lookups():
            raise JSONDecodeError

        self.connection = None

    def __del__(self):
        self.socket.close()
        if self.connection is socket:
            self.connection.close()

    def wait_to_redirect(self):
        request_sent: bool = False

        try:
            self.connection, addr = self.socket.accept()

            print('Got connection from', addr)
            request = self.connection.recv(4096).decode('utf-8', errors='ignore')
            request_line = request.splitlines()[0]
            method_type, path, _ = request_line.split()

            if method_type == 'GET':
                redirect_url = self.__lookups.get(path)

                if redirect_url:
                    self.connection.send(
                        REDIRECT_TEMPLATE.substitute(url=redirect_url).encode()
                    )
                else:
                    self.connection.send(
                        b"HTTP/1.1 404 Not Found\r\nContent-Length: 0\r\n\r\n"
                    )

                request_sent = True

        except socket.timeout:
            pass
        except KeyError as e:
            print(f'Lookup requested which does not exist: {e}')
        except IndexError as e:
            print(f'Unexpected HTTP request: {e}')
        except Exception as e:
            print(f'Unknown error: {e}')


        if self.connection:
            if not request_sent:
                try:
                    self.connection.send(
                        b"HTTP/1.1 500 Internal Server Error\r\nContent-Length: 0\r\n\r\n"
                    )
                except Exception as e:
                    print(f'Unable to send server error: {e}')

            self.connection.close()

    def update_lookups(self, new_path: None|str|Path = None) -> bool:
        """
        Updates the lookups dictionary - the path:url pairings on the server
        :param new_path: Optional - changes the json path which the server looks up
        :return: Whether a change has been made to the lookups dict
        """
        if new_path is not None:
            self.lookups_path = new_path

        if not Path(self.lookups_path).exists():
            with open(self.lookups_path, 'a') as file:
                file.write('{}')

        with open(self.lookups_path) as file:
            try:
                new_lookups: dict = json.loads(file.read())
            except JSONDecodeError:
                print('New Json is invalid - trying previous')
                return False

        if new_lookups == self.__lookups:
            return False
        else:
            self.__lookups = new_lookups.copy()
            return True