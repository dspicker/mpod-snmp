import os.path
import asyncio
import pysnmp.hlapi.v1arch.asyncio as psnmp


class mpodControl():

    mib_file = ""
    community_read = "public"
    community_write = "guru"
    hostname = ("141.2.243.129", 161)

    def __init__(self) -> None:
        self._find_mib_file()


    async def snmpget(self, mib_variable: str):
        varbinds = list()
        obj_type = psnmp.ObjectType(
            psnmp.ObjectIdentity("WIENER-CRATE-MIB", mib_variable, 801).add_asn1_mib_source("file:///usr/share/snmp")
        )
        varbinds.append(obj_type)
        res_varbinds = await self._snmpget_one(varbinds)
        #print(f"Debug: {res_varbinds}")


    async def _snmpget_one(self, var_binds):
        with psnmp.SnmpDispatcher() as snmp_dispatcher:
            iterator = await psnmp.get_cmd(
                snmp_dispatcher,
                psnmp.CommunityData(self.community_read),
                await psnmp.UdpTransportTarget.create(self.hostname),
                *var_binds,
            )
            error_indication, error_status, error_index, varbind_table = iterator
            if error_indication:
                print(error_indication)
            elif error_status:
                print(f"{error_status.prettyPrint()} at {error_index and var_binds[int(error_index) - 1][0] or "?"}")
            else:
                for varbind in varbind_table:
                    print(" = ".join([x.prettyPrint() for x in varbind]))
                    #x,y = varbind
                    #print(f"{float.fromhex(y)}")
                return varbind_table


    def _find_mib_file(self, mib_dir: str = ""):
        filename = "WIENER-CRATE-MIB.txt"
        directories = ["/usr/share/snmp/mibs", os.getcwd()]
        if mib_dir:
            directories.insert(0, os.path.abspath(mib_dir))
        for dir_ in directories:
            mib_path = os.path.join(dir_,filename)
            if os.path.isfile(mib_path):
                self.mib_file = os.path.abspath(mib_path)
                return mib_path
        raise FileNotFoundError("Could not find MIB file!")



if __name__ == "__main__":
    my_mpod = mpodControl()
    print(my_mpod.mib_file)

    asyncio.run(my_mpod.snmpget("outputVoltage"))