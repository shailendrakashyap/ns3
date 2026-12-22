import sys
from ns import ns


def main():
    # 1. Realistic Outdoor Wi-Fi Simulation Parameters
    num_nodes = 40          # 40 mobile nodes (e.g., pedestrians/vehicles in a campus)
    sim_time = 60.0         # 1 minute (60 seconds)
    radius = 500.0          # 500 m radius (1 km diameter -> forces 3 to 6 multi-hop links)
    packet_size = 1200      # UDP payload size in bytes
    data_rate = "2Mbps"     # Realistic multi-hop video/data stream over 802.11g
    port = 9

    # 2. Create Nodes
    nodes = ns.NodeContainer()
    nodes.Create(num_nodes)

    # 3. Configure Realistic IEEE 802.11g Wi-Fi
    wifi = ns.WifiHelper()
    wifi.SetStandard(ns.WIFI_STANDARD_80211g)

    # Use MinstrelWifiManager: dynamically adjusts PHY rate (6 Mbps to 54 Mbps) based on link quality
    wifi.SetRemoteStationManager("ns3::MinstrelWifiManager")

    # Enable RTS/CTS for packets > 500 bytes to mitigate hidden-terminal collisions
    ns.Config.SetDefault("ns3::WifiRemoteStationManager::RtsCtsThreshold", ns.StringValue("500"))

    # Configure Physics-Based Wireless Channel (Path Loss + Multipath Fading)
    wifi_channel = ns.YansWifiChannelHelper()
    wifi_channel.SetPropagationDelay("ns3::ConstantSpeedPropagationDelayModel")

    # Log-Distance Path Loss: Exponent 3.0 models suburban/outdoor obstructed environments
    wifi_channel.AddPropagationLoss("ns3::LogDistancePropagationLossModel",
                                    "Exponent", ns.DoubleValue(3.0),
                                    "ReferenceDistance", ns.DoubleValue(1.0),
                                    "ReferenceLoss", ns.DoubleValue(40.046))  # 2.4 GHz free-space loss at 1m

    # Nakagami Fading: Adds realistic signal fluctuations from reflections/buildings
    wifi_channel.AddPropagationLoss("ns3::NakagamiPropagationLossModel")

    # Configure Physical Layer with standard 20 dBm (100 mW) Wi-Fi transmit power
    wifi_phy = ns.YansWifiPhyHelper()
    wifi_phy.SetChannel(wifi_channel.Create())
    wifi_phy.Set("TxPowerStart", ns.DoubleValue(20.0))
    wifi_phy.Set("TxPowerEnd", ns.DoubleValue(20.0))

    # Configure Ad-Hoc MAC Layer (CSMA/CA)
    wifi_mac = ns.WifiMacHelper()
    wifi_mac.SetType("ns3::AdhocWifiMac")

    devices = wifi.Install(wifi_phy, wifi_mac, nodes)

    # Set MAC TX Queue capacity
    ns.Config.Set("/NodeList/*/DeviceList/*/$ns3::WifiNetDevice/Mac/Txop/Queue/MaxSize",
                  ns.QueueSizeValue(ns.QueueSize("500p")))

    # 4. Configure Realistic Pedestrian/Urban Vehicle Mobility (1.5 to 10 m/s)
    mobility = ns.MobilityHelper()

    disc_allocator = ns.ObjectFactory()
    disc_allocator.SetTypeId("ns3::RandomDiscPositionAllocator")
    disc_allocator.Set("X", ns.DoubleValue(0.0))
    disc_allocator.Set("Y", ns.DoubleValue(0.0))
    disc_allocator.Set("Rho", ns.StringValue(f"ns3::UniformRandomVariable[Min=0.0|Max={radius}]"))
    position_alloc = disc_allocator.Create().GetObject[ns.PositionAllocator]()

    mobility.SetPositionAllocator(position_alloc)
    mobility.SetMobilityModel(
        "ns3::RandomWaypointMobilityModel",
        "Speed", ns.StringValue("ns3::UniformRandomVariable[Min=1.5|Max=10.0]"),
        "Pause", ns.StringValue("ns3::ConstantRandomVariable[Constant=2.0]"),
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

    # 7. Setup Traffic Applications (Node 0 sends UDP packets to last node)
    dest_idx = num_nodes - 1
    sink_address = ns.InetSocketAddress(ns.Ipv4Address.GetAny(), port)
    packet_sink_helper = ns.PacketSinkHelper("ns3::UdpSocketFactory", sink_address.ConvertTo())
    sink_apps = packet_sink_helper.Install(nodes.Get(dest_idx))
    sink_apps.Start(ns.Seconds(1.0))
    sink_apps.Stop(ns.Seconds(sim_time))

    remote_address = ns.InetSocketAddress(interfaces.GetAddress(dest_idx), port)
    on_off_helper = ns.OnOffHelper("ns3::UdpSocketFactory", remote_address.ConvertTo())
    on_off_helper.SetConstantRate(ns.DataRate(data_rate), packet_size)

    client_apps = on_off_helper.Install(nodes.Get(0))
    client_apps.Start(ns.Seconds(5.0))
    client_apps.Stop(ns.Seconds(sim_time))

    # 8. Configure NetAnim Visualization
    anim = ns.AnimationInterface("real-wifi-olsr-animation.xml")
    anim.EnablePacketMetadata(True)
    anim.SetStartTime(ns.Seconds(5.0))
    anim.SetStopTime(ns.Seconds(25.0))
    anim.SetMaxPktsPerTraceFile(500000)
    anim.EnableIpv4RouteTracking("real-wifi-olsr-routes.xml", ns.Seconds(0), ns.Seconds(sim_time), ns.Seconds(5))

    for i in range(num_nodes):
        # Scale node size to 15m so nodes are clearly visible in a 1km x 1km area
        anim.UpdateNodeSize(i, 15.0, 15.0)
        if i == 0:
            anim.UpdateNodeDescription(nodes.Get(i), "Source (0)")
            anim.UpdateNodeColor(nodes.Get(i), 0, 200, 0)         # Green
        elif i == dest_idx:
            anim.UpdateNodeDescription(nodes.Get(i), f"Dest ({dest_idx})")
            anim.UpdateNodeColor(nodes.Get(i), 220, 0, 0)         # Red
        else:
            anim.UpdateNodeDescription(nodes.Get(i), f"Node {i}")
            anim.UpdateNodeColor(nodes.Get(i), 0, 120, 255)       # Blue

    # 9. Install FlowMonitor
    flowmon_helper = ns.FlowMonitorHelper()
    monitor = flowmon_helper.InstallAll()

    # 10. Run Simulation
    ns.Simulator.Stop(ns.Seconds(sim_time))
    print(f"Running realistic {num_nodes}-node 802.11g OLSR simulation (500m radius, Minstrel rate adaptation)...")
    ns.Simulator.Run()

    # 11. Calculate and Print Performance Metrics
    monitor.CheckForLostPackets()
    classifier = flowmon_helper.GetClassifier().__deref__()
    stats = monitor.GetFlowStats()

    print("\n" + "=" * 60)
    print("REAL-WORLD WI-FI PERFORMANCE METRICS")
    print("=" * 60)

    for flow_id, flow_stats in stats:
        tuple_info = classifier.FindFlow(flow_id)

        if tuple_info.destinationPort != port:
            continue

        tx_packets = flow_stats.txPackets
        rx_packets = flow_stats.rxPackets
        lost_packets = flow_stats.lostPackets
        rx_bytes = flow_stats.rxBytes

        duration = (flow_stats.timeLastRxPacket.GetSeconds() -
                    flow_stats.timeFirstTxPacket.GetSeconds())

        throughput_mbps = (rx_bytes * 8.0) / (duration * 1e6) if duration > 0 else 0.0
        pdr = (rx_packets / tx_packets) * 100.0 if tx_packets > 0 else 0.0
        avg_delay_ms = (flow_stats.delaySum.GetSeconds() / rx_packets) * 1000.0 if rx_packets > 0 else 0.0
        avg_jitter_ms = (flow_stats.jitterSum.GetSeconds() / (rx_packets - 1)) * 1000.0 if rx_packets > 1 else 0.0

        print(f"Flow {flow_id}: {tuple_info.sourceAddress} -> {tuple_info.destinationAddress}")
        print(f"  Tx Packets      : {tx_packets}")
        print(f"  Rx Packets      : {rx_packets}")
        print(f"  Lost Packets    : {lost_packets}")
        print(f"  Packet Delivery : {pdr:.2f} %")
        print(f"  Throughput      : {throughput_mbps:.2f} Mbps")
        print(f"  Avg Delay       : {avg_delay_ms:.2f} ms")
        print(f"  Avg Jitter      : {avg_jitter_ms:.2f} ms")

    monitor.SerializeToXmlFile("real-wifi-olsr-flowmon.xml", True, True)
    print("=" * 60)
    print("Traces saved: 'real-wifi-olsr-flowmon.xml' and 'real-wifi-olsr-animation.xml'")

    ns.Simulator.Destroy()


if __name__ == "__main__":
    main()
