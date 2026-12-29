from zonefile_parser.record import Record
from enum import IntEnum
import re
class RecordEnum(IntEnum):
    NAME = 0
    TTL = 1
    RCLASS = 2
    RTYPE = 3
    RDATA = 4
    MX_PRIORITY = 4
    MX_HOST = 5
    SOA_MNAME = 4
    SOA_RNAME = 5
    SOA_SERIAL = 6
    SOA_REFRESH = 7
    SOA_RETRY = 8
    SOA_EXPIRE = 9
    SOA_MINIMUM = 10
    SRV_PRIORITY = 4
    SRV_WEIGHT= 5
    SRV_PORT = 6
    SRV_HOST = 7
    CAA_FLAG = 4
    CAA_TAG = 5
    CAA_VALUE = 6
# TODO unit test
def parse_record(parts:list) -> Record:
    record = Record()

    record.set_name(parts[RecordEnum.NAME])
    record.set_ttl(parts[RecordEnum.TTL])
    record.set_rclass(parts[RecordEnum.RCLASS].upper())
    record.set_rtype(parts[RecordEnum.RTYPE].upper())
    




    # Preserve all DNSSEC fields in presentation order as a single value.
    if record.rtype in {"DS", "NSEC", "DNSKEY", "RRSIG"}:
        record.set_rdata({"value": " ".join(parts[RecordEnum.RDATA:])})
    elif record.rtype not in ["MX","SOA","SRV","CAA"]:

        # if the rdata is surrounded by round brackets they can be removed
        # as they are just containers for the data within, see RFC1035 5.1
        rdata = re.sub(
            # a round bracket at the end or start
            re.compile(r"(^\()|(\)$)"),
            "",
            parts[RecordEnum.RDATA]
        )


        record.set_rdata({
            "value":rdata
        })
    elif record.rtype == "MX":
        # the record is a SOA, MX, SRV or CAA
        record.set_rdata({
            "priority": parts[RecordEnum.MX_PRIORITY],
            "host":parts[RecordEnum.MX_HOST]
        })
    elif record.rtype == "SOA":
        record.set_rdata({
                "mname": parts[RecordEnum.SOA_MNAME],
                "rname": parts[RecordEnum.SOA_RNAME],
                "serial": parts[RecordEnum.SOA_SERIAL],
                "refresh": parts[RecordEnum.SOA_REFRESH],
                "retry": parts[RecordEnum.SOA_RETRY],
                "expire": parts[RecordEnum.SOA_EXPIRE],
                "minimum": parts[RecordEnum.SOA_MINIMUM]
        })
    elif record.rtype == "SRV":
        record.set_rdata({
            "priority": parts[RecordEnum.SRV_PRIORITY],
            "weight": parts[RecordEnum.SRV_WEIGHT],
            "port": parts[RecordEnum.SRV_PORT],
            "host": parts[RecordEnum.SRV_HOST]
        })
    elif record.rtype == "CAA":
        record.set_rdata({
            "flag": parts[RecordEnum.CAA_FLAG],
            "tag": parts[RecordEnum.CAA_TAG],
            "value": parts[RecordEnum.CAA_VALUE],
        })



    return record





