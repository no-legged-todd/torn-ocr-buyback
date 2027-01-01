"""Offline tests for discord_to_sheet.py. No network or keys needed.

Run: python test_sync.py   (prints ALL PASS)
Needs: requests pillow "anthropic>=2.22,<3" "gspread>=6,<7"
The sample order is the plushie screenshot used for the first live test.
"""
import copy, inspect, json, re
from unittest import mock
import anthropic, gspread, httpx2 as httpx
import discord_to_sheet as d

L=[("Teddy Bear Plushie",7,3395),("Sheep Plushie",9,4410),("Red Fox Plushie",105,3313275),("Panda Plushie",1,50023),
("Nessie Plushie",21,630840),("Lion Plushie",39,2340468),("Kitten Plushie",3,1527),("Jaguar Plushie",21,304017),
("Daffodil",49,14847),("Camel Plushie",1,73324)]
O={"total":6736126,"items":[dict(name=a,quantity=b,line_total=c) for a,b,c in L]}

class Fake:
    def __init__(s): s.t={k:[] for k in d.TABS}; s.l=None
    def rows(s,n): return [dict(zip(d.TABS[n],r)) for r in s.t[n]]
    def last_id(s): return s.l
    def save(s,o,i,l): s.t["Orders"]+=o; s.t["Items"]+=i; s.l=l
    def replace(s,n,r): s.t[n]=r
def msg(i,h=0,img=True):
    return dict(id=str(i),type=0,channel_id="5",content="" if img else "hi",timestamp=f"2026-12-{17+h//24:02d}T{h%24:02d}:00:00.000000+00:00",
      author=dict(username="u"),attachments=[dict(url="x",content_type="image/png")] if img else [])
s=Fake()
def go(m,orders,raw,problem=""):
    with mock.patch.object(d,"discord_get",return_value={"guild_id":"9"}),mock.patch.object(d,"new_messages",return_value=[m]),\
      mock.patch.object(d,"message_images",return_value=[("image/png","x",raw)] if m["attachments"] else []),\
      mock.patch.object(d,"read_screenshots",return_value=(orders,problem)),mock.patch.object(d,"mark_posts"): d.run(s,"5")
    return s.t["Orders"][-1][5:7] if s.t["Orders"] else None
spent=lambda:s.t["Summary"][0][1]
inv=lambda n:next(r for r in s.t["Inventory"] if r[0]==n)
assert go(msg(100),[O],b"a")==["OK",""]; assert spent()==6736126 and inv("Red Fox Plushie")[1:4]==[105,31555,31555]
go(msg(100),[O],b"a"); assert len(s.t["Orders"])==1                       # rerun of same message
assert go(msg(101,1),[O],b"a")[0]=="Duplicate" and spent()==6736126       # repost
assert go(msg(102,2),[O],b"b")[0]=="Check"                                # same content, new image
b=copy.deepcopy(O); b["items"].pop(); r=go(msg(103,50),[b],b"c"); assert r[0]=="Check" and "add to" in r[1],r   # cropped
b=copy.deepcopy(O); b["items"][2]["quantity"]=15; r=go(msg(104,51),[b],b"d"); assert "Red Fox" in r[1],r          # misread qty
b={"total":32000*10,"items":[dict(name="red fox  plushie",quantity=10,line_total=320000)]}
assert go(msg(105,52),[b],b"e")[0]=="OK"; assert inv("Red Fox Plushie")[1:3]==[115,32000]; assert s.t["Price Changes"][0][2:5]==[31555,32000,445]
n=len(s.t["Orders"]); go(msg(106,53),[],b"meme"); go(msg(107,54,False),[],b""); assert len(s.t["Orders"])==n and s.l=="107"
assert go(msg(108,55),[],b"z","unreadable")[0]=="Check"
before=spent(); row=next(r for r in s.t["Orders"] if r[0]=="103-1"); row[5]="ok"; go(msg(109,56,False),[],b""); assert spent()==before+6736126 # approve
s.t["Items"].append(["","","Daffodil",-9,"",""]); q=inv("Daffodil")[1]; go(msg(110,57,False),[],b""); assert inv("Daffodil")[1]==q-9
# blank-content detection, paging
with mock.patch.object(d,"discord_get",return_value=[dict(id="1",type=0,content="",attachments=[],embeds=[])]):
    try: d.new_messages("5",None); assert 0
    except RuntimeError as e: assert "Intent" in str(e)
pages=[[msg(i) for i in range(300,200,-1)],[msg(301)]]; calls=[]
with mock.patch.object(d,"discord_get",side_effect=lambda p,q:(calls.append(q["after"]),pages[len(calls)-1])[1]):
    r=d.new_messages("5","200"); assert len(r)==101 and r[0]["id"]=="201" and calls==["200","300"]
# real SDK against a fake server: request shape + parse
seen={}
def h(req):
    seen.update(json.loads(req.content)); return httpx.Response(200,json=dict(id="m",type="message",role="assistant",model="x",stop_reason="end_turn",stop_sequence=None,usage=dict(input_tokens=1,output_tokens=1),content=[dict(type="text",text=json.dumps({"orders":[O]}))]))
real=anthropic.Anthropic
with mock.patch.object(anthropic,"Anthropic",lambda **k: real(api_key="k",http_client=httpx.Client(transport=httpx.MockTransport(h)),**k)):
    assert d.read_screenshots([("image/png","eA==",b"x")])==([O],""); assert seen["output_config"]["format"]["type"]=="json_schema"
# gspread signatures used
# Sheet class against a mock book: confirm header guard and save payload
wb=mock.MagicMock(); ws=[]
for i,(n,hd) in enumerate(d.TABS.items()):
    w=mock.MagicMock(); w.title=n; w.id=i; w.row_count=200; w.row_values.return_value=hd; ws.append(w)
wb.worksheets.return_value=ws
with mock.patch.dict("os.environ",GOOGLE_SERVICE_ACCOUNT="{}",GOOGLE_SHEET_ID="z"),mock.patch.object(gspread,"service_account_from_dict") as g:
    g.return_value.open_by_key.return_value=wb; S=d.Sheet()
    S.save([["1-1","t","=EVIL()",5]],[["1-1","t","a",1,2,"=X"]],"1"); q=wb.batch_update.call_args[0][0]["requests"]
    assert q[0]["appendCells"]["rows"][0]["values"][2]=={"userEnteredValue":{"stringValue":"=EVIL()"}} and len(q)==3
    ws[0].row_values.return_value=["mine"]
    try: d.Sheet(); assert 0
    except RuntimeError: pass
# reactions
calls=[]
def fake(method,path,params=None,body=None):
    calls.append((method,path,body)); r=mock.Mock(); r.text=""
    r.status_code=404 if "/999/" in path and method!="DELETE" else 204
    if r.status_code==404: r.text='{"code": 10008}'
    return r
s2=Fake(); s2.t["Orders"]=[["1-1","","","","","OK","","",""],["2-1","","","","","Check","Rows add up wrong","",""],["2-2","","","","","OK","","",""],["999-1","","","","","OK","","",""]]
with mock.patch.object(d,"discord_call",side_effect=fake): d.mark_posts(s2,"5")
assert s2.t["Reactions"]==[["id 1","\u2705"],["id 2","\u26a0\ufe0f"],["id 999",d.GONE]], s2.t["Reactions"]
assert [c[0] for c in calls]==["PUT","PUT","POST","PUT"] and "Rows add up wrong" in calls[2][2]["content"]
calls.clear(); s2.t["Orders"][1][5]="ok"
with mock.patch.object(d,"discord_call",side_effect=fake): d.mark_posts(s2,"5")
assert [c[0] for c in calls]==["DELETE","PUT"] and s2.t["Reactions"][1][1]=="\u2705", calls
calls.clear()
with mock.patch.object(d,"discord_call",side_effect=fake): d.mark_posts(s2,"5")
assert calls==[]
# Bazaar tab: off without a key, rows built and sorted, errors keep the old rows and hide the key
class R:
    def __init__(s,j): s.j=j
    def json(s): return s.j
it=lambda n,q,p,m,u=():dict(id=1,name=n,type="Flower",quantity=q,price=p,market_price=m,uids=[dict(uid=k,price=x) for k,x in enumerate(u)],item_details=None)
good={"bazaar":{"exists":True,"is_open":True,"items":[it("Crocus",54,8247,7209),it("Heather",699,40250,34955),it("Knife",3,None,100,(110,120,110)),it("Odd",1,5,0)]}}
s3=Fake()
with mock.patch.dict(d.os.environ,{"TORN_BAZAAR_KEY":""}),mock.patch.object(d.requests,"get") as g: d.update_bazaar(s3,"5"); assert not g.called
with mock.patch.dict(d.os.environ,{"TORN_BAZAAR_KEY":"SECRETKEY"}):
    with mock.patch.object(d.requests,"get",return_value=R(good)) as g,mock.patch.object(d,"post_bazaar"): d.update_bazaar(s3,"5")
    assert "SECRETKEY" not in str(g.call_args.args)+str(g.call_args.kwargs["params"])
    assert [r[:6] for r in s3.t["Bazaar"]]==[["Heather","Flower",699,40250,34955,15.1],["Crocus","Flower",54,8247,7209,14.4],["Knife","Flower",2,110,100,10.0],["Knife","Flower",1,120,100,20.0],["Odd","Flower",1,5,"",""]],s3.t["Bazaar"]
    for bad in (dict(return_value=R({"error":{"code":2,"error":"Incorrect key"}})),dict(side_effect=d.requests.ConnectionError("down"))):
        with mock.patch.object(d.requests,"get",**bad),mock.patch("builtins.print") as p,mock.patch.object(d,"post_bazaar") as pb: d.update_bazaar(s3,"5"); assert not pb.called
        assert "Warning" in str(p.call_args) and "SECRETKEY" not in str(p.call_args) and len(s3.t["Bazaar"])==5
# Bazaar post: reposted silently, then the older one is deleted; forums edit one post; no IDs in the log
class D:
    def __init__(s,c,j): s.status_code=c; s.j=j; s.text=json.dumps(j)
    def json(s): return s.j
rows=s3.t["Bazaar"]
class Discord:
    """A pretend Discord that stores posts. fail(method,path) can return a reply to use instead, or "lost"."""
    def __init__(s,**ch): s.ch={k[1:]:v for k,v in ch.items()}; s.msgs={}; s.n=100; s.log=[]; s.fail=lambda m,p:None; s.archived=set()
    def up(s,c): return [i for (x,i),m in s.msgs.items() if x==c]
    def add(s,c,i,content,who="bot"): s.msgs[c,i]=dict(id=i,content=content,author=dict(id=who))
    def __call__(s,m,p,params=None,body=None):
        s.log.append((m,p)); f=s.fail(m,p); q=p.split("?")[0].split("/")[2:]
        if f and f!="lost": return f
        if m=="POST":
            s.n+=1; i=str(s.n); s.last=body
            if q[1]=="threads": s.ch[i]=11; s.add(i,i,body["message"]["content"]); return D(201,{"id":i})
            if f!="lost": s.add(q[0],i,body["content"])
            return D(200,{"id":i,"author":{"id":"bot"}})
        if len(q)==1:
            if m=="PATCH": s.archived.discard(q[0])
            return D(200,{"type":s.ch[q[0]]}) if q[0] in s.ch else D(404,{"code":10003})
        if len(q)==2: return D(200,[x for (c,_),x in s.msgs.items() if c==q[0]])
        if (q[0],q[2]) not in s.msgs: return D(404,{"code":10008})
        if m=="DELETE": del s.msgs[q[0],q[2]]; return D(204,None)
        if m=="PATCH":
            if q[0] in s.archived: return D(400,{"code":50083})
            s.msgs[q[0],q[2]]["content"]=body["content"]
        return D(200,s.msgs[q[0],q[2]])
dc=Discord(c5=0,c6=15); s4=Fake(); book=lambda:[[v[3:] for v in r] for r in s4.t["Bazaar Post"]]
def post(t,fail=lambda m,p:None):
    dc.log.clear(); dc.fail=fail
    with mock.patch.object(d,"discord_call",side_effect=dc),mock.patch("builtins.print") as p:
        try: d.post_bazaar(s4,t,rows,True)
        except RuntimeError as e: return str(e)
    return str(p.call_args or "")
assert post("5")=="" and dc.up("5")==["101"] and book()==[["5","5","101"]]
assert dc.last["allowed_mentions"]=={"parse":[]} and dc.last["flags"]==4096
assert "40,250" in dc.last["content"] and "34,955" not in dc.last["content"] and "Market" not in dc.last["content"]   # listed price only
assert post("5")=="" and dc.up("5")==["102"] and book()==[["5","5","102"]]
order=[x for x in dc.log if x[1].endswith(("/messages","/102","/101"))]
assert order==[("POST","/channels/5/messages"),("GET","/channels/5/messages/102"),("DELETE","/channels/5/messages/101"),("GET","/channels/5/messages/101")],order   # post, check, delete, check
lost=iter(["lost"]); assert post("5",lambda m,p: next(lost,None) if m=="POST" else None)=="" and dc.up("5")==["104"]   # first try vanished: posted again
assert "older posts were kept" in post("5",lambda m,p:"lost" if m=="POST" else None) and dc.up("5")==["104"]             # never vanishes the last post
assert post("5")=="" and dc.up("5")==["107"] and book()==[["5","5","107"]]
assert "50013" not in post("5",lambda m,p:D(403,{"code":50013}) if m=="POST" else None) and dc.up("5")==["107"]
assert "still up" in post("5",lambda m,p:D(500,{}) if m=="DELETE" else None) and dc.up("5")==["107","108"]                # remembered and retried
assert "still up" in post("5",lambda m,p:D(204,None) if m=="DELETE" else None) and len(dc.up("5"))==3                    # Discord says deleted, but it's still there
dc.add("5","1",d.BAZAAR_TITLE+" stray"); dc.add("5","2","hello"); dc.add("5","3",d.BAZAAR_TITLE+" copied by a person","someone")
assert post("5")=="" and dc.up("5")==["2","3","110"] and book()==[["5","5","110"]]                                      # strays go, other messages stay
assert post("6")=="" and dc.up("5")==["2","3"] and dc.up("111")==["111"] and book()==[["6","111","111"]]                 # moved to a forum
dc.archived.add("111"); assert post("6")=="" and not dc.archived and not any(m=="POST" for m,_ in dc.log)
del dc.msgs["111","111"]; assert post("6")=="" and dc.up("112")==["112"] and book()==[["6","112","112"]]
m=d.bazaar_message([["Item number %d"%i,"x",9999,1234567890,1234567890,1,""] for i in range(200)],False); assert len(m)<=2000 and "more in the sheet" in m and "closed" in m
assert "Nothing in stock" in d.bazaar_message([],True)
with mock.patch.dict(d.os.environ,{"TORN_BAZAAR_KEY":"K","DISCORD_BAZAAR_CHANNEL_ID":"9"}),mock.patch.object(d.requests,"get",return_value=R(good)),\
  mock.patch.object(d,"post_bazaar",side_effect=d.requests.ConnectionError("/channels/123456")) as pb,mock.patch("builtins.print") as p: d.update_bazaar(s3,"5")
assert pb.call_args.args[1]=="9" and "Warning" in str(p.call_args) and "123456" not in str(p.call_args)
# The Google timer must point at a workflow that exists and can be started by hand, and must hold no token
gs=open("hourly_timer.gs",encoding="utf-8").read()
wf=re.search(r'WORKFLOW = "(.+?)"',gs).group(1)
assert "workflow_dispatch:" in open(".github/workflows/"+wf,encoding="utf-8").read()
assert not re.search(r"gh[pousr]_\w{20}|github_pat_\w{20}",gs)
print("ALL PASS")
