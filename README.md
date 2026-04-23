# 🌐 SDN Host Discovery Controller (Ryu & OpenFlow 1.3)

This repository contains a custom Software-Defined Networking (SDN) application built using the Ryu framework. The controller actively monitors a network topology, dynamically discovering and mapping connecting hosts by analyzing incoming traffic via OpenFlow 1.3 protocols.

This project serves as a practical implementation of core SDN and network operation concepts, demonstrating reactive flow programming, Ethernet frame parsing, and dynamic state tracking.

## 🧠 Core Architecture & Logic

The controller operates as the "brain" of the network, managing connected OpenFlow switches. It relies on two primary event handlers to discover hosts:

### 1. Proactive Flow Installation (`EventOFPSwitchFeatures`)
When a switch connects to the Ryu controller, the application immediately installs a **Table-Miss Flow Entry** (Priority 0). 
* **Purpose:** If a switch receives a packet it doesn't know how to route, this rule forces the switch to encapsulate the packet and forward it directly to the controller via a `Packet-In` message.

### 2. Reactive Host Discovery (`EventOFPPacketIn`)
When the controller receives unknown traffic from the switches, it triggers the core discovery logic:
* **Frame Parsing:** The controller strips the packet to the Data Link Layer to extract the Ethernet frame.
* **LLDP Filtering:** The script explicitly drops packets with EtherType `35020` (Link Layer Discovery Protocol). This is crucial, as switches use LLDP to discover each other; filtering it prevents the controller from falsely registering switches as end-hosts.
* **State Mapping:** If the Source MAC address is novel, the controller maps it to the specific Switch Datapath ID (DPID) and the physical ingress port, updating the `mac_to_port` database and logging the event.

---

## 🛠️ Prerequisites

To run this simulation, you will need a Linux environment (Ubuntu is highly recommended) with the following tools installed:
* **Python 3.x**
* **Mininet** (For creating the virtual network topology)

---

## 🚀 Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/Harsh-157-ctrl/SDN_Host_Discovery.git](https://github.com/Harsh-157-ctrl/SDN_Host_Discovery.git)
   cd SDN_Host_Discovery