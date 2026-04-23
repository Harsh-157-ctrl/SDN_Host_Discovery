from ryu.base import app_manager
from ryu.controller import ofp_event
from ryu.controller.handler import MAIN_DISPATCHER, CONFIG_DISPATCHER
from ryu.controller.handler import set_ev_cls
from ryu.ofproto import ofproto_v1_3
from ryu.lib.packet import packet
from ryu.lib.packet import ethernet

class HostDiscoveryApp(app_manager.RyuApp):
    # Specify the OpenFlow version (1.3 is the standard)
    OFP_VERSIONS = [ofproto_v1_3.OFP_VERSION]

    def __init__(self, *args, **kwargs):
        super(HostDiscoveryApp, self).__init__(*args, **kwargs)
        
        # This dictionary is our "Discovery Database"
        # It maps: Switch DPID -> Source MAC -> Port Number
        self.mac_to_port = {}

    @set_ev_cls(ofp_event.EventOFPSwitchFeatures, CONFIG_DISPATCHER)
    def switch_features_handler(self, ev):
        """
        This runs when a switch connects to the controller.
        We use it to install the 'table-miss' flow entry.
        """
        datapath = ev.msg.datapath
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser

        # Match everything (table-miss)
        match = parser.OFPMatch()
        
        # Action: Send to the controller
        actions = [parser.OFPActionOutput(ofproto.OFPP_CONTROLLER,
                                          ofproto.OFPCML_NO_BUFFER)]
        
        # Install the flow (Priority 0 is the lowest, acting as a fallback)
        self.add_flow(datapath, 0, match, actions)

    def add_flow(self, datapath, priority, match, actions):
        """Helper function to install flow rules on the switch"""
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser
        inst = [parser.OFPInstructionActions(ofproto.OFPIT_APPLY_ACTIONS, actions)]
        mod = parser.OFPFlowMod(datapath=datapath, priority=priority,
                                match=match, instructions=inst)
        datapath.send_msg(mod)

    @set_ev_cls(ofp_event.EventOFPPacketIn, MAIN_DISPATCHER)
    def _packet_in_handler(self, ev):
        """
        This runs every time the controller receives a Packet-In message.
        This is where the actual host discovery happens.
        """
        msg = ev.msg
        datapath = msg.datapath
        dpid = datapath.id
        in_port = msg.match['in_port']

        # Parse the packet to get the Ethernet frame
        pkt = packet.Packet(msg.data)
        eth = pkt.get_protocols(ethernet.ethernet)[0]

        # Ignore LLDP (Link Layer Discovery Protocol) packets used for switch-to-switch discovery
        if eth.ethertype == 35020:
            return

        src_mac = eth.src

        # Initialize the dictionary for this switch if it doesn't exist
        self.mac_to_port.setdefault(dpid, {})

        # --- HOST DISCOVERY LOGIC ---
        # If we have never seen this MAC address on this switch before, log it!
        if src_mac not in self.mac_to_port[dpid]:
            self.logger.info("🟢 NEW HOST DISCOVERED! | Switch ID: %s | Host MAC: %s | Attached to Port: %s", 
                             dpid, src_mac, in_port)
            
            # Save the host to our database
            self.mac_to_port[dpid][src_mac] = in_port