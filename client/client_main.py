import client

# CONSTANTS
HOMEHOST = "192.168.1.122"
SCHOOLHOST = "10.56.84.65"
LOCALHOST = "127.0.0.1"
GRANNYHOST = "192.168.1.138"
MARSHOST = "10.240.202.14"
MY_PORT = 13108

currenthost = MARSHOST

client = client.ChatClient(currenthost, MY_PORT)
client.connect()