"""
mini PCIe → M.2 Key E adapter with USB solder pads

Bridges a mini PCIe slot (Reform 2 / RCORE V2) to an M.2 Key E WiFi+BT card.
Routes PCIe lanes and USB D+/D- between the two connectors.
USB D+/D- are also exposed on a 4-pin JST-PH header to wire
directly to the Reform 2 motherboard's J9 or J14 (USB_INT1/INT2).

Board dimensions: ~30mm × 22mm (half mini PCIe footprint)
PCB layers: 2
"""

from circuit_synth import Component, Net, circuit


@circuit(name="mPCIe_M2_USB_Adapter")
def mpcie_m2_usb_adapter():

    # ----------------------------------------------------------------
    # Connectors
    # ----------------------------------------------------------------

    # mini PCIe edge connector (plugs into Reform 2 mPCIe slot)
    j1 = Component(
        symbol="Connector:Bus_PCI_Express_Mini",
        ref="J1",
        value="miniPCIe_Edge",
        footprint="Connector_PCI_Express:miniPCIe_Card_EdgeConnector",
    )

    # M.2 Key E socket (accepts Intel AX200/AX210 or similar WiFi+BT card)
    j2 = Component(
        symbol="Connector:Bus_M.2_Socket_E",
        ref="J2",
        value="M2_KeyE_Socket",
        footprint="Connector_M.2:M.2_Socket_Wuerth_2013100000",
    )

    # 4-pin JST-PH header: USB D+/D- to Reform 2 J9/J14 (USB_INT1/INT2)
    # Pinout: 1=GND, 2=GND, 3=USB_D-, 4=USB_D+
    j3 = Component(
        symbol="Connector_Generic:Conn_01x04",
        ref="J3",
        value="USB_to_J9_J14",
        footprint="Connector_JST:JST_PH_B4B-PH-K_1x04_P2.00mm_Vertical",
    )

    # ----------------------------------------------------------------
    # Nets
    # ----------------------------------------------------------------

    # Power
    vcc_3v3    = Net("+3V3")
    gnd        = Net("GND")

    # PCIe lane 0
    pcie_refclk_p = Net("PCIE_REFCLK_P")
    pcie_refclk_n = Net("PCIE_REFCLK_N")
    pcie_tx_p     = Net("PCIE_TX_P")
    pcie_tx_n     = Net("PCIE_TX_N")
    pcie_rx_p     = Net("PCIE_RX_P")
    pcie_rx_n     = Net("PCIE_RX_N")
    pcie_perst_n  = Net("PCIE_PERST_N")
    pcie_wake_n   = Net("PCIE_WAKE_N")
    pcie_clkreq_n = Net("PCIE_CLKREQ_N")
    pcie_wdis_n   = Net("PCIE_W_DISABLE_N")

    # USB 2.0 (Bluetooth on the M.2 card)
    usb_dp = Net("USB_DP")
    usb_dm = Net("USB_DM")

    # ----------------------------------------------------------------
    # mini PCIe connector wiring
    # Pin numbers per Bus_PCI_Express_Mini symbol
    # ----------------------------------------------------------------
    j1["REFCLK+"]    += pcie_refclk_p
    j1["REFCLK-"]    += pcie_refclk_n
    j1["PETp0"]      += pcie_tx_p        # PCIe TX+ from host
    j1["PETn0"]      += pcie_tx_n
    j1["PERp0"]      += pcie_rx_p        # PCIe RX+ to host
    j1["PERn0"]      += pcie_rx_n
    j1["~{PERST}"]   += pcie_perst_n
    j1["~{WAKE}"]    += pcie_wake_n
    j1["~{CLKREQ}"]  += pcie_clkreq_n
    j1["~{W_DISABLE}"] += pcie_wdis_n
    j1["USB_D+"]     += usb_dp
    j1["USB_D-"]     += usb_dm
    j1["+3V3AUX"]    += vcc_3v3
    j1["GND"]        += gnd

    # ----------------------------------------------------------------
    # M.2 Key E socket wiring
    # Pin numbers per Bus_M.2_Socket_E symbol
    # ----------------------------------------------------------------
    j2["REFCLKp0"]   += pcie_refclk_p
    j2["REFCLKn0"]   += pcie_refclk_n
    j2["PETp0"]      += pcie_tx_p        # host TX → card RX
    j2["PETn0"]      += pcie_tx_n
    j2["PERp0"]      += pcie_rx_p        # card TX → host RX
    j2["PERn0"]      += pcie_rx_n
    j2["~{PERST0}"]  += pcie_perst_n
    j2["~{PEWAKE0}"] += pcie_wake_n
    j2["~{CLKREQ0}"] += pcie_clkreq_n
    j2["~{W_DISABLE1}"] += pcie_wdis_n
    j2["USB_D+"]     += usb_dp
    j2["USB_D-"]     += usb_dm
    j2["3.3V"]       += vcc_3v3
    j2["GND"]        += gnd

    # ----------------------------------------------------------------
    # JST-PH USB header — wire to Reform 2 J9 or J14
    # ----------------------------------------------------------------
    j3[1] += gnd
    j3[2] += gnd
    j3[3] += usb_dm
    j3[4] += usb_dp

    # ----------------------------------------------------------------
    # Decoupling — 100nF on 3V3 near M.2 socket
    # ----------------------------------------------------------------
    c1 = Component(
        symbol="Device:C_Small",
        ref="C1",
        value="100nF",
        footprint="Capacitor_SMD:C_0402_1005Metric",
    )
    c1[1] += vcc_3v3
    c1[2] += gnd


if __name__ == "__main__":
    circ = mpcie_m2_usb_adapter()

    circ.generate_kicad_project(
        project_name="mpcie_m2_usb_adapter",
        placement_algorithm="hierarchical",
        generate_pcb=True,
    )

    print("✅ mPCIe → M.2 Key E USB adapter generated")
    print("📁 Open: mpcie_m2_usb_adapter/mpcie_m2_usb_adapter.kicad_pro")
    print()
    print("Board notes:")
    print("  - 2-layer, 30×22mm (half mini PCIe)")
    print("  - J3 (JST-PH 4-pin): wire USB_DM/USB_DP to Reform 2 J9 or J14")
    print("  - Route USB D+/D- as matched-length pair, keep short")
    print("  - Route PCIe differential pairs with controlled impedance (85Ω)")
