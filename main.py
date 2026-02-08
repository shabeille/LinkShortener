import argparse
from time import time

from server import ServerSocket


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('port', type=int, help='The port on which the server will listen')
    parser.add_argument('-t', '--time', default=600, type=float, help='Time (seconds) before refreshing lookups dictionary on server')
    parser.add_argument('-p', '--path', default='lookups.json', help='The path to the json file used for lookups. Defaults to ./lookups.json. Creates a blank one if one does not exist.')
    parser.add_argument('-b', '--backlog', default=10, help='Specify the backlog for the HTTP server. This is the max amount of concurrent connections the queue will hold before refusing')
    args = parser.parse_args()

    # Create a socket object
    # The timeout is the same as the passed in time arg cuz its clever lol
    server_socket = ServerSocket(args.port, args.path, args.backlog, args.time)
    print('Server is listening')

    last_update = time()

    while True:
        server_socket.wait_to_redirect()

        if time() - last_update >= args.time:
            if server_socket.update_lookups():
                print('Successfully updated json')
            last_update = time()


if __name__ == '__main__':
    main()

