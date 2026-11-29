SOFT3201 Application Protocol Specification

1. Protocol Overview

The application uses TCP to transfer network monitoring information from a server to a client. The information is sent as JSON data using UTF-8 encoding.

Each message contains a fixed-size 9-byte binary header followed by the JSON payload.


2. Header Layout

Field           Size            Description

Magic value     4 bytes         Identifies the protocol as RMON

Message type    1 byte          Identifies the type of message

Payload length  4 bytes         Specifies the payload size in bytes

Total header size: 9 bytes.

The header uses the format !4sBI in Python. The ! specifies network byte order (big-endian).


3. Message Types

    -Type 1: Client request. The payload length is 0 bytes.

    -Type 2: Server response. Contains the network monitoring information as JSON.


4. Payload Format

The server collects the hostname, network interfaces, IP addresses and routing information.

The information is stored in Python dictionaries and lists, converted into JSON using json.dumps() and encoded into UTF-8 bytes using .encode("utf-8").

The maximum accepted payload size is 4096 bytes.


5. Message Framing

The client and server use sendall() to send the complete message.

The recv_exact() function receives the required number of bytes. It continues receiving data until the requested size is reached or the connection closes.

The receiver first reads the 9-byte header. It then reads the payload using the length specified in the header.


6. Validation

The receiver checks the magic value, message type and payload length.

The client also checks that the received data is valid UTF-8 and JSON, and checks for the required fields: hostname, interfaces, addresses and routes.

Invalid headers, incomplete messages and malformed JSON are rejected.