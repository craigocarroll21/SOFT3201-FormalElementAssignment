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

7. Technical Discussion


    7.1 Serialization

    The server collects network information and stores the results in Python dictionaries and lists. These structures hold information such as the hostname, network interfaces, IP addresses and routes.

    The json.dumps() function converts the Python data into JSON text. The .encode("utf-8") method then converts the JSON text into bytes so the information can be sent over the TCP connection.

    On the client side, .decode("utf-8") converts the received bytes back into text. The json.loads() function converts the JSON text back into Python dictionaries and lists.


    7.2 UTF-8 Encoding

    UTF-8 converts text into bytes for network transmission. Different characters use different numbers of bytes. Standard English characters usually use one byte, while some other characters use two, three or four bytes.

    This means the number of characters in a message is not always equal to the number of bytes. The program uses len(json_data) after encoding to calculate the actual payload size in bytes. This value is included in the protocol header.


    7.3 Binary Representation

    The application uses Python's struct module to create and read the binary header.

    The format !4sBI defines three fields:

    4s: A four-byte magic value used to identify the protocol.

    B: A one-byte unsigned integer used for the message type.

    I: A four-byte unsigned integer used for the payload length.

    The total header size is nine bytes. The struct.pack() function creates the header, while struct.unpack() reads its fields.


    7.4 Endianness

    Endianness describes the order in which bytes represent multi-byte numbers.

    Big-endian stores the most significant byte first. Little-endian stores the least significant byte first.

    The application uses network byte order, which is big-endian. The ! at the beginning of the struct format specifies this order. Both the client and server use the same format so they interpret the header consistently.


    7.5 TCP Stream Framing

    TCP provides a continuous stream of bytes. It does not guarantee that one send operation will arrive as one receive operation.

    The application uses a fixed-size nine-byte header to identify the message type and payload length. The receiver reads the header first, then uses the payload length to determine how many bytes to collect.

    The recv_exact() function keeps receiving data until the requested number of bytes arrives or the connection closes. This prevents the program from processing incomplete messages.
    

    7.6 Message Validation

    The client and server check the received header before processing a message. They validate the magic value, message type and declared payload length.

    The client checks that the JSON payload does not exceed 4096 bytes. It also checks for valid UTF-8, valid JSON and the required fields: hostname, interfaces, addresses and routes.

    If the connection closes before the complete message arrives, or the data fails validation, the program reports an error instead of processing the incomplete or invalid information.