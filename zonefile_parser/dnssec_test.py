import pytest

import zonefile_parser


@pytest.mark.parametrize("rtype, value", [
    ("DS", "1657 8 2 AABBCCDD"),
    ("NSEC", "next.example. NS SOA RRSIG NSEC DNSKEY"),
    ("DNSKEY", "256 3 8 Ab+/Cd=="),
    ("RRSIG", "NS 8 0 518400 20210528050000 20210515040000 14631 . Ab+/Cd=="),
])
def test_complete_rdata(rtype, value):
    text = f".\t86400\tIN\t{rtype}\t{value}"
    record, = zonefile_parser.parse(text)

    assert record.name == "."
    assert record.ttl == "86400"
    assert record.rclass == "IN"
    assert record.rtype == rtype
    assert record.rdata == {"value": value}

    line = f"{record.name} {record.ttl} {record.rclass} {rtype} {record.rdata['value']}"
    parsed, = zonefile_parser.parse(line)
    assert vars(parsed) == vars(record)


def test_parenthesized_rdata_and_inherited_owner():
    text = """$TTL 1h
example. IN ds 1657 8 2 ( AABB CCDD )
    nsec next.example. ( NS
SOA RRSIG NSEC
DNSKEY )
    dnskey 256 3 8 (
Ab+/ ; first part
Cd== )
    60 IN rrsig NS 8 1 3600 (
20210528050000
20210515040000 14631 example.
Ab+/Cd== )
"""
    records = zonefile_parser.parse(text)
    assert [r.name for r in records] == ["example."] * 4
    assert [r.ttl for r in records] == [3600, 3600, 3600, "60"]
    assert [(r.rtype, r.rdata["value"]) for r in records] == [
        ("DS", "1657 8 2 AABB CCDD"),
        ("NSEC", "next.example. NS SOA RRSIG NSEC DNSKEY"),
        ("DNSKEY", "256 3 8 Ab+/ Cd=="),
        ("RRSIG", "NS 8 1 3600 20210528050000 20210515040000 14631 example. Ab+/Cd=="),
    ]


def test_other_records_keep_their_existing_format():
    text = 'a TXT ("DS " "test")\nb TYPE65400 opaque\nc IN MX 10 mail.example.'
    txt, other, mx = zonefile_parser.parse(text)
    assert txt.rdata == {"value": "DS test"}
    assert other.rdata == {"value": "opaque"}
    assert mx.rdata == {"priority": "10", "host": "mail.example."}


def test_inherit_relative_owner_after_origin():
    text = """$ORIGIN example.
host IN A 192.0.2.1
    IN RRSIG SOA 8 1 3600 20210528050000 20210515040000 14631 example. Ab+/Cd==
    IN NSEC next.example. A RRSIG NSEC
"""
    records = zonefile_parser.parse(text)
    assert [r.name for r in records] == ["host.example."] * 3
    assert [r.rtype for r in records] == ["A", "RRSIG", "NSEC"]
