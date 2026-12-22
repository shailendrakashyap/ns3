This file contains models for the ns3 programs.

1. SM1_16N_80211g_HighRate_12Mbps.pdf
2. SM2_16N_80211b_Baseline_PCAP.pdf
3. SM3_160N_80211g_Dense_MultiHop.pdf
4. SM4_16N_80211b_Baseline_NetAnim.pdf
5. SM5_16N_80211b_Baseline_FlowMon.pdf
6. SM6_40N_80211g_Realistic_Minstrel_Fading.pdf



# Compact Scientific Identifiers 

## 1. Model I: 16-Node IEEE 802.11g ERP-OFDM (48 Mbps) Range-Bounded OLSR MANET under 12 Mbps CBR Load
## 2. Model II: 16-Node IEEE 802.11b DSSS (1 Mbps) Range-Bounded OLSR MANET with PCAP Trace Instrumentation
## 3. Model III: 160-Node Dense Multi-Hop IEEE 802.11g ERP-OFDM OLSR MANET (\(R_{\max} = 1.5\text{ km}\), 7 Mbps CBR)
## 4. Model IV: 16-Node IEEE 802.11b DSSS OLSR MANET with Full NetAnim Route-Tracking & FlowMonitor Telemetry
## 5. Model V: 16-Node IEEE 802.11b DSSS OLSR MANET Configured for Headless FlowMonitor QoS Evaluation
## 6. Model VI: 40-Node IEEE 802.11g Minstrel-Adaptive OLSR MANET over Log-Distance (γ = 3.0) & Nakagami Fading Channels



Here are detailed scientific names for the six system models, incorporating their exact network topology, PHY/MAC standard, rate control scheme, channel propagation model, mobility model, routing protocol, traffic load, and instrumentation framework:

# Detailed Scientific System Model Names

## • System Model 1:Sparse Mobile Ad-Hoc Network (16 Nodes, 5 km Radius) Operating Over IEEE 802.11g ERP-OFDM (48 Mbps Fixed Rate) with Ideal Range-Bounded Propagation (\(R_{\max} = 3.5\text{ km}\)), Random Waypoint Mobility (5–20 m/s), Proactive OLSR Routing, and Saturated 12 Mbps UDP-CBR Traffic

## • System Model 2:Sparse Mobile Ad-Hoc Network (16 Nodes, 5 km Radius) Operating Over IEEE 802.11b DSSS (1 Mbps Fixed Rate) with Ideal Range-Bounded Propagation (\(R_{\max} = 3.5\text{ km}\)), Random Waypoint Mobility (5–20 m/s), Proactive OLSR Routing, Low-Rate 10 kbps UDP-CBR Traffic, and Full-Device PCAP Packet Capture

## • System Model 3:High-Density Multi-Hop Mobile Ad-Hoc Network (160 Nodes, 5 km Radius) Operating Over IEEE 802.11g ERP-OFDM (48 Mbps Fixed Rate) with Short-Range Ideal Propagation (\(R_{\max} = 1.5\text{ km}\)), Random Waypoint Mobility (5–20 m/s), Proactive OLSR Routing, and 7 Mbps UDP-CBR Traffic

## • System Model 4:Visually Instrumented Sparse Mobile Ad-Hoc Network (16 Nodes, 5 km Radius) Operating Over IEEE 802.11b DSSS (1 Mbps Fixed Rate) with Ideal Range-Bounded Propagation (\(R_{\max} = 3.5\text{ km}\)), Random Waypoint Mobility (5–20 m/s), Proactive OLSR Routing, 10 kbps UDP-CBR Traffic, and Spatio-Temporal NetAnim/FlowMonitor Tracing

## • System Model 5:QoS-Benchmarking Sparse Mobile Ad-Hoc Network (16 Nodes, 5 km Radius) Operating Over IEEE 802.11b DSSS (1 Mbps Fixed Rate) with Ideal Range-Bounded Propagation (\(R_{\max} = 3.5\text{ km}\)), Random Waypoint Mobility (5–20 m/s), Proactive OLSR Routing, 10 kbps UDP-CBR Traffic, and Headless FlowMonitor Telemetry

## • System Model 6:Suburban Multi-Hop Mobile Ad-Hoc Network (40 Nodes, 500 m Radius) Operating Over IEEE 802.11g with Minstrel Dynamic Rate Adaptation, RTS/CTS Collision Avoidance, Log-Distance Path Loss (γ = 3.0) and Nakagami Multipath Fading, Pedestrian-to-Vehicular Random Waypoint Mobility (1.5–10 m/s), Proactive OLSR Routing, and 2 Mbps UDP-CBR Traffic
