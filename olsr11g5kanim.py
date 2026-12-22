import sys
from ns import ns


def main():
    # 1. Simulation Parameters
    num_nodes = 160
    sim_time = 60.0        # 1 minute (60 seconds)
    radius = 5000.0        # 5 km radius in meters
    max_range = 1500.0     # Transmission range in meters
    packet_size = 1200     # Max UDP payload without IP fragmentation (1500 MTU - 20 IP - 8 UDP)
    data_rate = "7Mbps"   # 7,000 kbps application traffic rate
    port = 9

    # 2. Create 160 Nodes
    nodes = ns.NodeContainer()
    nodes.Create(num_nodes)

    # 3. Configure Wi-Fi (IEEE 802.11g with 48 Mbps ERP-OFDM)
    wifi = ns.WifiHelper()
    wifi.SetStandard(ns.WIFI_STANDARD_80211g)
    wifi.SetRemoteStationManager("ns3::ConstantRateWifiManager",
                                 "DataMode", ns.StringValue("ErpOfdmRate48Mbps"),
                                 "ControlMode", ns.StringValue("ErpOfdmRate24Mbps"))

    # Configure Wireless Channel & Physical Layer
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

    # Increase Wi-Fi MAC TX Queue capacity to prevent buffer drops at 7 Mbps
    ns.Config.Set("/NodeList/*/DeviceList/*/$ns3::WifiNetDevice/Mac/Txop/Queue/MaxSize",
                  ns.QueueSizeValue(ns.QueueSize("500p")))

    # 4. Configure Random Mobility within a 5 km Radius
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
        "Speed", ns.StringValue("ns3::UniformRandomVariable[Min=5.0|Max=20.0]"),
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

    # 7. Setup Traffic Applications (Node 0 sends UDP packets to Node 159)
    sink_address = ns.InetSocketAddress(ns.Ipv4Address.GetAny(), port)
    packet_sink_helper = ns.PacketSinkHelper("ns3::UdpSocketFactory", sink_address.ConvertTo())
    sink_apps = packet_sink_helper.Install(nodes.Get(159))
    sink_apps.Start(ns.Seconds(1.0))
    sink_apps.Stop(ns.Seconds(sim_time))

    remote_address = ns.InetSocketAddress(interfaces.GetAddress(159), port)
    on_off_helper = ns.OnOffHelper("ns3::UdpSocketFactory", remote_address.ConvertTo())
    on_off_helper.SetConstantRate(ns.DataRate(data_rate), packet_size)

    client_apps = on_off_helper.Install(nodes.Get(0))
    client_apps.Start(ns.Seconds(5.0))
    client_apps.Stop(ns.Seconds(sim_time))

    # 8. Configure NetAnim Visualization (Connection Lines & Routing Paths)
    anim = ns.AnimationInterface("adhoc-olsr-animation.xml")
    anim.EnablePacketMetadata(True)               # Draws animated lines/arrows during communication
    anim.SetStartTime(ns.Seconds(5.0))            # Start animation when data flow begins
    anim.SetStopTime(ns.Seconds(15.0))            # Cap at 10 seconds to keep XML file under ~100 MB
    anim.SetMaxPktsPerTraceFile(5000000)
    anim.EnableIpv4RouteTracking("adhoc-olsr-routes.xml", ns.Seconds(0), ns.Seconds(sim_time), ns.Seconds(10))


    # # 8. Configure NetAnim Visualization (Connection Lines & Routing Paths)
    # anim = ns.AnimationInterface("adhoc-olsr-animation.xml")
    # anim.EnablePacketMetadata(True)
    # anim.EnableIpv4RouteTracking("adhoc-olsr-routes.xml", ns.Seconds(0), ns.Seconds(sim_time), ns.Seconds(5))
    
    # anim = ns.AnimationInterface("adhoc-olsr-animation.xml")
    # anim.EnablePacketMetadata(True)               # Draws animated lines/arrows during communication
    # anim.SetStartTime(ns.Seconds(1.0))            # Start animation when data transmission begins
    # anim.SetStopTime(ns.Seconds(20.0))            # Record a 15-second window to keep XML size manageable at 36 Mbps
    # anim.SetMaxPktsPerTraceFile(500000)
    # anim.EnableIpv4RouteTracking("adhoc-olsr-routes.xml", ns.Seconds(0), ns.Seconds(sim_time), ns.Seconds(5))

    for i in range(num_nodes):
        # Scale node size to 1500m so nodes are clearly visible in a 10km x 10km area
        anim.UpdateNodeSize(i, 150.0, 150.0)
        if i == 0:
            anim.UpdateNodeDescription(nodes.Get(i), "Source (0)")
            anim.UpdateNodeColor(nodes.Get(i), 0, 200, 0)      # Green
        elif i == 159:
            anim.UpdateNodeDescription(nodes.Get(i), "Dest (159)")
            anim.UpdateNodeColor(nodes.Get(i), 220, 0, 0)      # Red
        else:
            anim.UpdateNodeDescription(nodes.Get(i), f"Node {i}")
            anim.UpdateNodeColor(nodes.Get(i), 0, 120, 255)    # Blue

    # 9. Install FlowMonitor on all nodes
    flowmon_helper = ns.FlowMonitorHelper()
    monitor = flowmon_helper.InstallAll()

    # 10. Run Simulation
    ns.Simulator.Stop(ns.Seconds(sim_time))
    print("Running 1-minute 160-node 802.11g OLSR Ad-Hoc simulation at 7 Mbps...")
    ns.Simulator.Run()

    # 11. Calculate and Print Performance Metrics
    monitor.CheckForLostPackets()
    classifier = flowmon_helper.GetClassifier().__deref__()
    stats = monitor.GetFlowStats()

    total_tx_packets = 0
    total_rx_packets = 0
    total_lost_packets = 0
    total_rx_bytes = 0
    total_delay = 0.0
    total_jitter = 0.0
    flow_duration = 0.0

    print("\n" + "=" * 60)
    print("PERFORMANCE METRICS (DATA FLOWS)")
    print("=" * 60)

    for flow_id, flow_stats in stats:
        tuple_info = classifier.FindFlow(flow_id)

        # Filter out OLSR control traffic (UDP port 698) to measure only app traffic (port 9)
        if tuple_info.destinationPort != port:
            continue

        tx_packets = flow_stats.txPackets
        rx_packets = flow_stats.rxPackets
        lost_packets = flow_stats.lostPackets
        rx_bytes = flow_stats.rxBytes

        total_tx_packets += tx_packets
        total_rx_packets += rx_packets
        total_lost_packets += lost_packets
        total_rx_bytes += rx_bytes

        # Calculate active flow duration in seconds
        duration = (flow_stats.timeLastRxPacket.GetSeconds() -
                    flow_stats.timeFirstTxPacket.GetSeconds())
        if duration > flow_duration:
            flow_duration = duration

        throughput_mbps = (rx_bytes * 8.0) / (duration * 1e6) if duration > 0 else 0.0
        pdr = (rx_packets / tx_packets) * 100.0 if tx_packets > 0 else 0.0
        avg_delay_ms = (flow_stats.delaySum.GetSeconds() / rx_packets) * 1000.0 if rx_packets > 0 else 0.0
        avg_jitter_ms = (flow_stats.jitterSum.GetSeconds() / (rx_packets - 1)) * 1000.0 if rx_packets > 1 else 0.0

        total_delay += flow_stats.delaySum.GetSeconds()
        total_jitter += flow_stats.jitterSum.GetSeconds()

        print(f"Flow {flow_id}: {tuple_info.sourceAddress} -> {tuple_info.destinationAddress}")
        print(f"  Tx Packets      : {tx_packets}")
        print(f"  Rx Packets      : {rx_packets}")
        print(f"  Lost Packets    : {lost_packets}")
        print(f"  Packet Delivery : {pdr:.2f} %")
        print(f"  Throughput      : {throughput_mbps:.2f} Mbps")
        print(f"  Avg Delay       : {avg_delay_ms:.2f} ms")
        print(f"  Avg Jitter      : {avg_jitter_ms:.2f} ms")

    # Export full FlowMonitor stats to XML for external parsing
    monitor.SerializeToXmlFile("adhoc-olsr-flowmon.xml", True, True)
    print("=" * 60)
    print("Full XML stats saved to 'adhoc-olsr-flowmon.xml'")
    print("NetAnim trace saved to 'adhoc-olsr-animation.xml'")
    print("NetAnim routes saved to 'adhoc-olsr-routes.xml'")

    ns.Simulator.Destroy()


if __name__ == "__main__":
    main()
