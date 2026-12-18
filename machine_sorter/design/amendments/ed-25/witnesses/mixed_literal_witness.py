"""Synthetic structural witness only (no mathematical executable).
Build using existing bootstrap schema; no production meta projection imported.
Run from repository root with PYTHONPATH=. /path/mixed_literal_witness.py [output-dir].
"""
import hashlib
import json
from pathlib import Path
import sys
from machine_exchange import tagged, rational
from machine_sorter.tests.builders import (
    DASH, command, table, column, bundle_scalar, bundle_table, section,
    writer, edge, step, edge_map, rules, approved,
)
from machine_sorter import check as check_rules

def build():
    def lit(name, value):
        return tagged("Literal", {name:value})
    rid="meta.witness"
    body=rules(rid,"1.0.0","meta.witness.schema","1.0.0",
        commands=(command("produce","P02","WitnessRequest","WitnessResult"),
                  command("consume","P03","ReadRequest","ReadResult")),
        tables=(table("Sample","Witness.Sample",("sample_id",),("P02",),("P03",)),),
        columns=(column("Sample","sample_id",1,"ID",DASH,"required",True),
                 column("Sample","number",2,"INT",DASH,"required",False),
                 column("Sample","ratio",3,"RAT",DASH,"required",False),
                 column("Sample","label",4,"TEXT",DASH,"required",False),
                 column("Sample","enabled",5,"BOOL",DASH,"required",False)),
        bundles=(bundle_scalar("WitnessRequest","n","NAT","required"),
                 bundle_table("WitnessResult","samples","Sample","required"),
                 bundle_scalar("ReadRequest","chosen","ID","required"),
                 bundle_scalar("ReadResult","ok","BOOL","required")),
        sections=(section("WitnessRequest","P02",("read",),"input","produce"),
                  section("WitnessResult","P02",("read",),"output","produce"),
                  section("ReadRequest","P03",("read",),"input","consume"),
                  section("ReadResult","P03",("read",),"output","consume")),
        writers=(writer("WitnessRequest","fixture","fixture"),
                 writer("WitnessResult","out","invocation","P02","produce"),
                 writer("ReadRequest","edge","edge",edge_id="W-01"),
                 writer("ReadResult","out","invocation","P03","consume")),
        edges=(edge("W-01",rid,"WitnessResult",rid,"ReadRequest"),),
        edge_steps=(
            step("W-01","main",1,"start",table="Sample"),
            step("W-01","main",2,"filter",column="Sample.number",values=(lit("int",0),lit("int",-2))),
            step("W-01","main",3,"filter",column="Sample.ratio",values=(lit("rat",rational(2,3)),lit("rat",rational(-1,2)))),
            step("W-01","main",4,"filter",column="Sample.label",values=(lit("text","é"),lit("text","zero"))),
            step("W-01","main",5,"status",column="Sample.enabled",ok_values=(lit("bool",False),),blocked_values=(lit("bool",True),)),
            step("W-01","main",6,"status",column="Sample.enabled",ok_values=(lit("bool",False),),blocked_values=()),
            step("W-01","main",7,"expect",cardinality="exactly-one"),
        ),
        edge_maps=(edge_map("W-01","main","a","Sample.sample_id","scalar","same-key","sample",to_field="ReadRequest.chosen"),),
    )
    # A present empty collection is not an absent collection.
    body["relations"]=()
    body["description"]="Independent structural witness — no mathematical result"
    return approved(body)

if __name__=="__main__":
    rb,ab,rh,ah=build()
    result=check_rules(rb,ab)
    assert result.passed, result.csv_bytes
    for name, data, digest, collection, empty in (
        ("MIXED_RULES.json",rb,rh,"edge_steps","relations"),
        ("MIXED_ARCHITECTURE.json",ab,ah,"arch_edge_steps","arch_relations"),
    ):
        obj=json.loads(data)["payload"]
        assert obj[empty]==[]
        values=[(s["step"],slot,s[slot]) for s in obj[collection] for slot in ("values","ok_values","blocked_values") if slot in s]
        print(name,len(data),digest,values)
        if len(sys.argv)>1:
            Path(sys.argv[1],name).write_bytes(data)
