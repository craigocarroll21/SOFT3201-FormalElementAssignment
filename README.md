# SOFT3201-FormalElementAssignment
Programming for Networked Systems - TU716

# Part 1 - Local Network Monitoring Application
This project is a python based network monitoring application. It collects local network info using commands in linux and saves the results in JSON format.

Commands used:
    - ip -json link show
    - ip -json address show
    - ip -json route show
    - hostname

The program saves the collected information to a file called local_network.json.

This JSON file contains:
    - Hostname
    - Network interfaces
    - IP addresses
    - Routes

Run the program from a linux terminal using:

    python3 localmon.py

# Part 2 - TCP Client / Server Application
Part 2 extends the network monitoring application using TCP client / server communication.

The server collects network information and sends it to the client using JSON data.

The client receives the information, validates it, displays the results and saves the data to remote_network.json.

Running the server:

    - Open a Linux terminal and run:
        python3 remotemon.py -r

    - The server listens on port 7777 by default

Running the client:

    - Open a 2nd Linux terminal and run:
        python3 remotemon.py -t

    - The client connects to the server using the default ip address 127.0.0.1 and port 7777.

Command-line options:

    -r Runs the server
    -t Runs the client
    -p Sets the TCP port. Default 7777
    -ip Sets the server IP address. Default 127.0.0.1
    
Output:

    - The client saves the received network information to
        remote_network.json

