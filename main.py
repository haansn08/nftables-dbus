import asyncio
import dbus_next as dbus
import nftables

nft = nftables.Nftables()

class NftIPSetInterface(dbus.service.ServiceInterface):    
    def __init__(self, polkit):
        self._polkit = polkit
        super().__init__("at.kikeriki.nftables.IpSet0")

    @dbus.service.method()
    async def AddElement(self, elements: "as"):
        auth_result = await self._polkit.call_check_authorization(
            #TODO: what to put for parameter subject?
        )
        nftcmd = {"nftables": [
            {"add": {"element": {
                "family": "inet",
                "table": "filter",
                "name": "bad",
                "elem": elements
            }}}
        ]}
        

async def main():
    bus = await dbus.aio.MessageBus(bus_type=dbus.BusType.SYSTEM).connect()
    print(f"we are {bus.unique_name}")
    
    # get polkit interface
    polkit_introspection = await bus.introspect(
        "org.freedesktop.PolicyKit1",
        "/org/freedesktop/PolicyKit1/Authority"
    )
    polkit_proxy_object = bus.get_proxy_object(
        "org.freedesktop.PolicyKit1",
        "/org/freedesktop/PolicyKit1/Authority",
        polkit_introspection
    )
    polkit_interface = polkit_proxy_object.get_interface(
        "org.freedesktop.PolicyKit1.Authority"
    )
    print(polkit_interface)
    
    nft_ipset_interface = NftIPSetInterface()
    bus.export("/at/kikeriki/nftables/inet/filter/bad", nft_ipset_interface)
    #await bus.request_name("at.kikeriki.nftables")
    await bus.wait_for_disconnect()
    
asyncio.run(main())
