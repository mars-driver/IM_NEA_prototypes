import socket
import selectors
import cbor2

class Client:
    def __init__(self):
        self.name = None

class ChatServer:
    def __init__(self, host, port):
        self.host = host
        self.port = port
        self.socket = None
        self.clients = {}
        self.read_selector = selectors.DefaultSelector()
        self.write_selector = selectors.DefaultSelector()

    def init_server(self):
        """
        sets up the initial server information
        """
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.bind((self.host, self.port))
        self.socket.listen()
        print(f"Server is listening on port {self.port}...")
        self.read_selector.register(self.socket, selectors.EVENT_READ, self.accept_connection)

    def accept_connection(self, server_socket):
        """
        initialises a connection with a new client
        """
        client_socket, address = server_socket.accept()
        print(f"Connected with {str(address)}")
        print("Registering client...")

        self.clients[client_socket] = Client()
        client_object = self.clients[client_socket]
        self.read_selector.register(client_socket, selectors.EVENT_READ, self.receive_message)
        self.write_selector.register(client_socket, selectors.EVENT_WRITE)

        # acquiring client name
        message_bytes = message_to_bytes("-NAME-", {})
        client_socket.send(message_bytes)
        name_bytes = client_socket.recv(1024)
        name_dict = cbor2.loads(name_bytes)
        assert name_dict["message_type"] == "-NAME-"
        name = name_dict["name"]
        client_object.name = name
        print("name of the client is " + name)
        message_bytes = message_to_bytes("-JOIN-", {"user": name})
        self.broadcast(client_socket, message_bytes)


    def receive_message(self, client_socket):
        """
        handles receiving incoming messages from clients and broadcasting to all other clients
        """
        message_bytes = client_socket.recv(1024)
        message_dict = cbor2.loads(message_bytes)
        if message_dict["message_type"] == "-TEXT-":
            self.broadcast(client_socket, cbor2.dumps(message_dict))
        else:
            print("other message")


    def broadcast(self, client_socket, message_bytes):
        """
        sends a message to every connected client other than the current one
        """
        if len(self.clients) > 0:
            for key, _ in self.write_selector.select(0):
                current_socket = key.fileobj
                if current_socket is not client_socket:
                    current_socket.send(message_bytes)
            print("broadcast:", message_bytes)

    def run(self):
        """
        runs the server
        """
        self.init_server()
        print("Running server...")
        while True:
            for key, _ in self.read_selector.select():
                socket, callback = key.fileobj, key.data
                try:
                    callback(socket)
                except:
                    name = self.clients[socket].name
                    print("socket error", name)
                    self.read_selector.unregister(socket)
                    self.write_selector.unregister(socket)
                    self.clients.pop(socket)
                    socket.close()
                    message_bytes = message_to_bytes("-DISCONNECT-", {"user": name})
                    self.broadcast(socket, message_bytes)

def message_to_bytes(message_type, values_dict):
    """
    A function which takes the message type and remaining items as parameters
    and returns the encoded equivalent in bytes
    """
    message_dict = {key: value for key,value in values_dict.items()}
    message_dict["message_type"] = message_type
    message_bytes = cbor2.dumps(message_dict)
    return message_bytes

def get_server_address():
    """
    returns the address which the server is currently running on
    """
    hostname = socket.gethostname()
    ip = socket.gethostbyname(hostname)
    return ip