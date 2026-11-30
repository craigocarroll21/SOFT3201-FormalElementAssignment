#!/usr/bin/env python3
#remotemon.py
#Author: Craig O Carroll
#Date: 29/11/2026
#ChatGPT was used to plan the program structure terminal. ChatGPT was also used at difficult points to offer guidence with adding and removing parts of code. Code is written by me 

import argparse
import socket
import json
import subprocess
import sys
import struct

#Function to run a command
def run_command(command):
    try:
        result = subprocess.run(command, capture_output=True, text=True, check=True)
        return result.stdout

    except subprocess.CalledProcessError as e:
        print(f"Error running command: {e}")
        sys.exit(1)
    
    except FileNotFoundError:
        print("Error: Command not found")
        sys.exit(1)

    except PermissionError:
        print("Error: Permission denied")
        sys.exit(1)

#Function to get local computer hostname
def get_hostname():
    try:
        hostname = run_command(["hostname"]).strip()
        print("Hostname:", hostname)
        return hostname

    except subprocess.CalledProcessError as e:
        print(f"Error getting hostname: {e.returncode}")
        sys.exit(1)

#Function to parse network info
def parse_network_info(data):
    try:
        if data == "":
            print("Error: No Network info received")
            sys.exit(1)
        return json.loads(data)
    except json.JSONDecodeError:
        print("Error: Invalid JSON data")
        sys.exit(1)

def recv_exact(sock, size):
    data = b""

    while len(data) < size:
        part = sock.recv(size - len(data))

        if not part:
            return None

        data += part

    return data

#Create command line argument parser for client and server modes
parser = argparse.ArgumentParser()
mode = parser.add_mutually_exclusive_group()
mode.add_argument("-r", action="store_true", help="Run in server mode")
mode.add_argument("-t", action="store_true", help="Run in client mode")

parser.add_argument("-p", type=int, default=7777, help="PORT")
parser.add_argument("-ip", default="127.0.0.1", help="Server IP")

args = parser.parse_args()

if args.r == False and args.t == False:
    print("ERROR: Please choose either server mode (-r) or client mode (-t)")
    sys.exit(1)

# Protocol header: 4-byte magic value, 1-byte message type and 4-byte payload length. Total header size is 9 bytes.

if args.r:
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind(("", args.p))
    server_socket.listen(1)
    print("Server listening on port", args.p)

    while True:
        connect_socket, address = server_socket.accept()
        print("Connection from", address)

        request_header = recv_exact(connect_socket, 9)

        if not request_header:
            print("Error: Failed to receive request header")
            connect_socket.close()
            continue
        print("Received request header:", request_header)

        magic, message_type, payload_length = struct.unpack("!4sBI", request_header)

        if magic == b"RMON" and message_type == 1 and payload_length == 0:
            print("Request header validated") 

            hostname = get_hostname()

            link_result = run_command(["ip", "-json", "link", "show"])
            address_result = run_command(["ip", "-json", "address", "show"])
            route_result = run_command(["ip", "-json", "route", "show"])

            interfaces = parse_network_info(link_result)
            addresses = parse_network_info(address_result)
            routes = parse_network_info(route_result)

            response_data = { 
                "hostname": hostname, 
                "interfaces": interfaces, 
                "addresses": addresses, 
                "routes": routes 
                }


            json_text = json.dumps(response_data)
            json_data = json_text.encode("utf-8")

            response_header = struct.pack("!4sBI", b"RMON", 2, len(json_data))

            try:
                connect_socket.sendall(response_header)
                connect_socket.sendall(json_data)

            except OSError:
                print("Error: Client disconnected during data transfer")
                connect_socket.close()
                continue

        else:    
            print("Error: Invalid request header")
            connect_socket.close()
            continue

if args.t:
    try:
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client_socket.connect((args.ip, args.p))
        print("Connected to server")

    except ConnectionRefusedError:
        print("Error: Could not connect to server. Make sure the server is running.")
        client_socket.close()
        sys.exit(1)

    request_header = struct.pack("!4sBI", b"RMON", 1, 0)
    client_socket.sendall(request_header)

    response_header = recv_exact(client_socket, 9)
    print("Received response header:", response_header)

    if not response_header:
        print("Error: Failed to receive response header")
        client_socket.close()
        sys.exit(1)

    magic, message_type, payload_length = struct.unpack("!4sBI", response_header)

    if magic == b"RMON" and message_type == 2:
        print("Response header validated")
    else:
        print("Error: Invalid response header")
        client_socket.close()
        sys.exit(1)
    
    if payload_length > 4096:
        print("Error: Payload too large")
        client_socket.close()
        sys.exit(1)
    
    json_data = recv_exact(client_socket, payload_length)

    if not json_data:
        print("Error: Failed to receive JSON data")
        client_socket.close()
        sys.exit(1)

    print("Received JSON size:", len(json_data), "bytes")

    try:
        json_text = json_data.decode("utf-8")
        received_data = json.loads(json_text)

        if not isinstance(received_data, dict):
            print("Error: Invalid JSON structure")
            sys.exit(1)

        if "hostname" not in received_data:
            print("Error: Missing hostname")
            sys.exit(1)
        
        
        if "interfaces" not in received_data:  
            print("Error: Missing interfaces")
            sys.exit(1)
        
        if "addresses" not in received_data:  
            print("Error: Missing addresses")
            sys.exit(1)
        
        if"routes" not in received_data:
            print("Error: Missing routes")
            sys.exit(1)
    
    except (UnicodeDecodeError, json.JSONDecodeError):
        print("Error: Invalid JSON data received")
        client_socket.close()
        sys.exit(1)

    print("hostname:", received_data["hostname"])

    print("Interfaces:")

    for interface in received_data["interfaces"]:
        print("Interface:", interface["ifname"])

    print("IP Addresses:")

    for interface in received_data["addresses"]:
        for address in interface["addr_info"]:
            print(interface["ifname"], ":", address["local"])

    print("Routes:")

    for route in received_data["routes"]:
        print("Destination:", route["dst"])
        print("Gateway:", route.get("gateway", "None"))

    with open("remote_network.json", "w") as file:
        json.dump(received_data, file, indent=4)

    print("Network information saved to remote_network.json")