import socket
import threading
import cbor2
import sign_up

class ChatClient:
    def __init__(self, host, port):
        self.host = host
        self.port = port
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.name = None

    def input_and_send_loop(self):
        """
        takes a message as an input from the user and sends it to the server
        """
        while True:
            message = input()
            print("> " + message)
            message_bytes = message_to_bytes("-TEXT-", {
                "content": message
            })
            self.socket.send(message_bytes)

    def connect(self):
        """
       uses sockets to establish a connection
        """
        self.socket.connect((self.host, self.port))
        print("Welcome! Would you like to sign up or log in?")
        valid = False
        while not valid:
            print("[Type 'S' or 'L' to continue]")
            signup_or_login = input()

            if signup_or_login == 'S':
                username = input("Enter new username: ")
                email = input("Enter new email: ")
                password = input("Enter a new password: ")
                password_again = input("Enter password again: ")
                values_dict, result = sign_up.sign_up((username, email, password, password_again))
                if result != "Sign up successful.":
                    print(result)
                    continue
                else:
                    message_bytes = message_to_bytes("-SIGNUP-", values_dict)
                    self.socket.send(message_bytes)

            elif signup_or_login == 'L':
                username = input("Login with username: ")
                password = input("Enter your password: ")
                message_bytes = message_to_bytes("-LOGIN-", {
                    "username": username,
                })
                self.socket.send(message_bytes)
                response = self.socket.recv(1024)
                message_dict = cbor2.loads(response)
                message_type = message_dict["message_type"]
                if message_type == "-RESULT-":
                    assert message_dict["success"] == False
                    print(message_dict["message"])
                    continue
                assert message_type == "-SALT-"
                salt = message_dict["salt"]
                hashed_password = sign_up.generate_hashed_password(password, salt)
                message_bytes = message_to_bytes("-PASSWORD-", {"hashed_password": hashed_password})
                self.socket.send(message_bytes)
            else:
                continue

            response = self.socket.recv(1024)
            message_dict = cbor2.loads(response)
            message_type = message_dict["message_type"]
            assert message_type == "-RESULT-"
            if not message_dict["success"]:
                print(message_dict["message"])
                continue
            valid = True

        print("Success! Type messages below:")

        threading.Thread(target=self.input_and_send_loop).start()

        while True:
            message_bytes = self.socket.recv(1024)
            message_dict = cbor2.loads(message_bytes)
            message_type = message_dict["message_type"]

            if message_type == "-TEXT-": # A message sent from a user to a chat room
                sender = message_dict["sender"]
                content = message_dict["content"]
                message = f"{sender}: {content}"
                print(message)

            elif message_type == "-JOIN-": # A message sent by the server when a user joins the chat room
                user = message_dict["user"]
                message = f"{user} joined the chat."
                print(message)

            elif message_type == "-DISCONNECT-": # A message sent by the server when a user leaves the chat room
                user = message_dict["user"]
                message = f"{user} has left the chat."
                print(message)


def message_to_bytes(message_type, values_dict):
    """
    A function which takes the message type and remaining items as parameters
    and returns the encoded equivalent in bytes
    """
    message_dict = {key: value for key,value in values_dict.items()}
    message_dict["message_type"] = message_type
    message_bytes = cbor2.dumps(message_dict)
    return message_bytes