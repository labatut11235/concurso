import json, pathlib, urllib.request, urllib.parse, xml.etree.ElementTree as ET, datetime, email.utils, sys
path=pathlib.Path("news.json")
data=json.loads(path.read_text()) if path.exists() else {"items":[]}
items={x["url"]:x for x in data.get("items",[])}
errors=[]
for contest,query in [("RFB",'"Receita Federal" "concurso" "analista tributário"'),("SEFAZ-DF",'"SEFAZ DF" concurso auditor fiscal'),("SEFAZ-RS",'"SEFAZ RS" concurso auditor fiscal'),("AFRFB",'"Receita Federal" concurso "auditor fiscal"'),("SEFAZ-BA","\"SEFAZ BA\" concurso auditor agente tributos"),("SEFAZ-TO","\"SEFAZ TO\" concurso auditor"),("SEFAZ-PR","\"SEFAZ PR\" concurso auditor"),("SEFAZ-SC","\"SEFAZ SC\" concurso auditor fiscal"),("SEFAZ-SP","\"SEFAZ SP\" concurso auditor fiscal"),("ISS Blumenau","\"Blumenau\" concurso auditor fiscal tributário"),("ISS Itajaí","\"Itajaí\" concurso auditor fiscal"),("ISS Sorocaba","\"Sorocaba\" concurso auditor fiscal"),("SEFAZ-RS Analista","\"SEFAZ RS\" concurso analista tributário")]:
    url="https://news.google.com/rss/search?"+urllib.parse.urlencode({"q":query,"hl":"pt-BR","gl":"BR","ceid":"BR:pt-419"})
    try:
        req=urllib.request.Request(url,headers={"User-Agent":"RadarFiscal/1.0"})
        with urllib.request.urlopen(req,timeout=30) as f: root=ET.fromstring(f.read(4_000_000))
        for node in root.findall("./channel/item"):
            link=node.findtext("link","")
            if not link.startswith("https://"): continue
            date=node.findtext("pubDate","")
            try: date=email.utils.parsedate_to_datetime(date).isoformat()
            except (ValueError,TypeError): date=""
            items[link]={"title":node.findtext("title","")[:500],"url":link,"source":node.findtext("source","Busca Google News"),"contest":contest,"published_at":date,"official":False}
    except Exception as e: errors.append(contest+": "+str(e))
if len(errors)==13: sys.exit("Falha em todas as buscas: "+"; ".join(errors))
data={"updated_at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"errors":errors,"items":sorted(items.values(),key=lambda x:x.get("published_at",""),reverse=True)[:1300]}
path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n")
print("Itens:",len(data["items"]),"Erros:",errors)
