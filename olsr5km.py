import sys
from ns import ns


def main():
    # 1. Simulation Parameters
    num_nodes = 16
    sim_time = 60.0        # Increased time so nodes have time to move and connect
    radius = 5000.0        # 5 km radius in meters
    max_range = 3500.0     # Transmission range (meters) so nodes can connect across 5 km
    packet_size = 1024
    data_rate = "10kbps"

    # Enable logging for the OnOff application and PacketSink
    ns.LogComponentEnable("OnOffApplication", ns.LOG_LEVEL_INFO)
    ns.LogComponentEnable("PacketSink", ns.LOG_LEVEL_INFO)

    # 2. Create 16 Nodes
    nodes = ns.NodeContainer()
    nodes.Create(num_nodes)

    # 3. Configure Wi-Fi (IEEE 802.11 uses CSMA/CA at the MAC layer)
    wifi = ns.WifiHelper()
    wifi.SetStandard(ns.WIFI_STANDARD_80211b)
    wifi.SetRemoteStationManager("ns3::ConstantRateWifiManager",
                                 "DataMode", ns.StringValue("DsssRate1Mbps"),
                                 "ControlMode", ns.StringValue("DsssRate1Mbps"))

    # Configure Wireless Channel & Physical Layer for long-range 5km scenario
    wifi_phy = ns.YansWifiPhyHelper()
    wifi_channel = ns.YansWifiChannelHelper()
    wifi_channel.SetPropagationDelay("ns3::ConstantSpeedPropagationDelayModel")
    wifi_channel.AddPropagationLoss("ns3::RangePropagationLossModel",
                                    "MaxRange", ns.DoubleValue(max_range))
    wifi_phy.SetChannel(wifi_channel.Create())

    # Configure Ad-Hoc MAC Layer (CSMA/CA)
    wifi_mac = ns.WifiMacHelper()
    wifi_mac.SetType("ns3::AdhocWifiMac")

    # Install Wi-Fi devices onto nodes
    devices = wifi.Install(wifi_phy, wifi_mac, nodes)

    # 4. Configure Random Mobility within a 5 km Radius
    mobility = ns.MobilityHelper()

    # Allocator to pick random (x, y) coordinates inside a 5000m radius circle centered at (0,0)
    disc_allocator = ns.ObjectFactory()
    disc_allocator.SetTypeId("ns3::RandomDiscPositionAllocator")
    disc_allocator.Set("X", ns.DoubleValue(0.0))
    disc_allocator.Set("Y", ns.DoubleValue(0.0))
    disc_allocator.Set("Rho", ns.StringValue(f"ns3::UniformRandomVariable[Min=0.0|Max={radius}]"))
    position_alloc = disc_allocator.Create().GetObject[ns.PositionAllocator]()

    # Set initial random positions inside the 5 km disc
    mobility.SetPositionAllocator(position_alloc)

    # Move nodes randomly to new waypoints inside the same 5 km disc
    mobility.SetMobilityModel(
        "ns3::RandomWaypointMobilityModel",
        "Speed", ns.StringValue("ns3::UniformRandomVariable[Min=5.0|Max=20.0]"), # 5 to 20 m/s
        "Pause", ns.StringValue("ns3::ConstantRandomVariable[Constant=2.0]"),     # 2s pause at waypoint
        "PositionAllocator", ns.PointerValue(position_alloc)
    )
    mobility.Install(nodes)

    # 5. Install Internet Stack with OLSR Routing Protocol
    olsr = ns.OlsrHelper()
    internet = ns.InternetStackHelper()
    internet.SetRoutingHelper(olsr)
    internet.Install(nodes)

    # 6. Assign IPv4 Addresses
    ipv4 = ns.Ipv4AddressHelper()
    ipv4.SetBase(ns.Ipv4Address("10.1.1.0"), ns.Ipv4Mask("255.255.255.0"))
    interfaces = ipv4.Assign(devices)

    # 7. Setup Traffic Applications (Node 0 sends UDP packets to Node 15)
    port = 9

    # Receiver (PacketSink on Node 15)
    sink_address = ns.InetSocketAddress(ns.Ipv4Address.GetAny(), port)
    packet_sink_helper = ns.PacketSinkHelper("ns3::UdpSocketFactory", sink_address.ConvertTo())
    sink_apps = packet_sink_helper.Install(nodes.Get(15))
    sink_apps.Start(ns.Seconds(1.0))
    sink_apps.Stop(ns.Seconds(sim_time))

    # Sender (OnOffApplication on Node 0)
    remote_address = ns.InetSocketAddress(interfaces.GetAddress(15), port)
    on_off_helper = ns.OnOffHelper("ns3::UdpSocketFactory", remote_address.ConvertTo())
    on_off_helper.SetConstantRate(ns.DataRate(data_rate), packet_size)

    # Start sending at 5.0s to give OLSR time to discover neighbors
    client_apps = on_off_helper.Install(nodes.Get(0))
    client_apps.Start(ns.Seconds(5.0))
    client_apps.Stop(ns.Seconds(sim_time))

    # 8. Enable PCAP tracing (optional)
    wifi_phy.EnablePcap("adhoc-olsr-5km", devices)

    # 9. Run Simulation
    ns.Simulator.Stop(ns.Seconds(sim_time))
    print("Starting 16-node OLSR Ad-Hoc simulation in a 5 km radius...")
    ns.Simulator.Run()
    ns.Simulator.Destroy()
    print("Simulation finished.")


if __name__ == "__main__":
    main()

