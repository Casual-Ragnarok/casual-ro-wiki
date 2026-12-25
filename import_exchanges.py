"""Extract Renewal barter and arrow facts from the same pinned rAthena commit."""
import json, subprocess, sys
from import_ra import REV, ROOT, write
from wiki_index import source
import yaml

def extract(repo):
    names={r["AegisName"].lower():r["Id"] for t in ("etc","equip","usable") for r in source("item_db_"+t)}
    def item(name):
        return names[name.lower()]
    def read(path):
        raw=subprocess.check_output(["git","-C",repo,"show",REV+":"+path])
        return yaml.load(raw.decode("utf-8-sig"),Loader=yaml.CSafeLoader)
    shops=[]
    seen=set()
    for entry in read("npc/re/merchants/barters.yml")["Footer"]["Imports"]:
        path=entry["Path"]
        assert path.startswith("npc/re/merchants/barters/")
        for shop in read(path).get("Body") or []:
            meta={k:v for k,v in shop.items() if k!="Items"}
            for offer in shop["Items"]:
                key=(shop["Name"],offer["Index"])
                assert key not in seen,key
                seen.add(key)
                cost=[dict(x,Id=item(x["Item"])) for x in offer.get("RequiredItems",[])]
                shops.append(dict(offer,Shop=meta,File=path,RequiredItems=cost,Id=item(offer["Item"])))
    arrows=[]
    path="db/create_arrow_db.yml"
    for row in read(path)["Body"]:
        products=[dict(x,Id=item(x["Item"])) for x in row["Make"]]
        arrows.append(dict(row,Make=products,Id=item(row["Source"]),Skill=147,File=path))
    print(len(set(s["Shop"]["Name"] for s in shops)),len(shops),len(arrows),sum(len(a["Make"]) for a in arrows))
    write("barters",shops)
    write("arrows",arrows)

if __name__=="__main__":
    extract(sys.argv[1])
