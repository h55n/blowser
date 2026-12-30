"""One private Xvfb display, one owned native window, real XTEST/ConfigureNotify.
Do not run outside the reviewed disposable CI guard. No external sites or user data.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import struct
import subprocess
import sys
import time
import zlib

TITLE = "Blowser live native synthetic fixture"
ROOT = Path(sys.argv[1]).resolve(strict=True)
BINARY = Path(sys.argv[2]).resolve(strict=True)
assert ROOT in BINARY.parents
OUT = ROOT / "out"
LOG = OUT / "live-native.log"
assert os.environ.get("DISPLAY", "").startswith(":")
assert os.environ.get("XAUTHORITY") and Path(os.environ["XAUTHORITY"]).is_file()
assert not os.environ.get("WAYLAND_DISPLAY")
assert not os.environ.get("XDG_SESSION_TYPE") == "wayland"

def cmd(*args):
    return subprocess.run(args, check=True, capture_output=True, text=True, timeout=6).stdout.strip()

def parse_records():
    records = []
    if not LOG.exists(): return records
    # Ignore only a currently incomplete trailing line, never complete failure records.
    contents = LOG.read_bytes()
    for line in contents[:contents.rfind(b"\n")+1].decode("utf-8", errors="strict").splitlines():
        if line.startswith("LIVE seq="):
            parts = line[5:].split(" ")
            values = dict(p.split("=",1) for p in parts)
            assert len(parts)==len(values)
            for key in ("seq","generation","presents","selected"): values[key] = int(values[key])
            for key in ("width","height","display_scale"): values[key] = float(values[key])
            if records:
                assert values["seq"] == records[-1]["seq"]+1
                assert values["generation"] >= records[-1]["generation"]
                assert values["presents"] >= records[-1]["presents"]
            records.append(values)
    return records

def await_record(prev, predicate, label, timeout=8):
    deadline=time.monotonic()+timeout
    last=None
    while time.monotonic()<deadline:
        if proc.poll() is not None:
            raise RuntimeError(f"{label}: native process exited {proc.returncode}; see raw log")
        rows=parse_records()
        last=rows[-1] if rows else None
        if last and last["seq"]>prev and predicate(last):
            return last
        time.sleep(.05)
    raise RuntimeError(f"{label}: expected live state/extent not reached; last={last}")

def geometry(xid):
    raw=cmd("xdotool","getwindowgeometry","--shell",xid)
    fields=dict(line.split("=",1) for line in raw.splitlines() if "=" in line)
    assert int(fields["WINDOW"]) == int(xid)
    return int(fields["WIDTH"]),int(fields["HEIGHT"])

def rect(record,key):
    vals=tuple(float(x) for x in record[key].split(","))
    assert len(vals)==4
    x,y,w,h=vals
    assert x>=0 and y>=0 and w>0 and h>0 and x+w<=record["width"] and y+h<=record["height"], (key,vals,record)
    return vals

def require_owned_window(xid):
    assert proc.poll() is None
    assert cmd("xdotool","getwindowname",xid)==TITLE
    assert cmd("xdotool","getwindowpid",xid)==str(proc.pid)

def click(xid,r,key):
    require_owned_window(xid)
    x,y,w,h=rect(r,key)
    assert cmd("xdotool","getwindowfocus")==xid
    cmd("xdotool","mousemove","--window",xid,str(int(x+w/2)),str(int(y+h/2)),"click","1")

def near(rgb,token):
    return all(abs(a-b)<=4 for a,b in zip(rgb,token))

def xwd_decode(path,expected):
    raw=path.read_bytes()
    assert 100<=len(raw)<=16*1024**2
    (header,version,fmt,depth,w,h,xoff,byte_order,unit,bitorder,pad,bpp,stride,visual,
     rm,gm,bm,bits_rgb,colormap_entries,ncolors,ww,wh,wx,wy,border)=struct.unpack(">25I",raw[:100])
    assert version==7 and fmt==2 and depth==24 and bpp==32 and visual==4
    assert xoff==0 and byte_order in (0,1) and border==0 and (w,h)==expected==(ww,wh)
    assert (rm,gm,bm)==(0xff0000,0x00ff00,0x0000ff)
    assert 100<header<=4096 and ncolors<=4096 and w*4<=stride<=w*4+64
    assert raw[100:header].rstrip(b"\0").decode("utf-8","strict")==TITLE
    offset=header+12*ncolors
    assert offset+stride*h==len(raw)
    return raw,w,h,stride,offset,("little" if byte_order==0 else "big")

def rgb_at(image,x,y):
    raw,w,h,stride,offset,order=image
    i=offset+y*stride+x*4
    n=int.from_bytes(raw[i:i+4],order)
    return (n>>16&255,n>>8&255,n&255)

def png_write(image,path):
    raw,w,h,stride,offset,order=image
    data=bytearray()
    for y in range(h):
        data.append(0)
        for x in range(w):
            data.extend(rgb_at(image,x,y))
    def chunk(kind,payload):
        return struct.pack(">I",len(payload))+kind+payload+struct.pack(">I",zlib.crc32(kind+payload))
    png=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,2,0,0,0))+chunk(b"IDAT",zlib.compress(data,6))+chunk(b"IEND",b"")
    with path.open("xb") as f: f.write(png)
    check=path.read_bytes()
    assert check==png
    i=8
    while i<len(check):
        n,kind=struct.unpack_from(">I4s",check,i)
        assert i+12+n<=len(check)
        data=check[i+8:i+8+n]
        assert zlib.crc32(kind+data)==struct.unpack_from(">I",check,i+8+n)[0]
        i+=12+n
    assert i==len(check)
    return {"png_dimensions":[w,h],"png_bytes":len(check),"png_sha256":hashlib.sha256(check).hexdigest()}

def validate_mapped_pixels(image,record,label):
    roles={"a": (25,28,34) if record["selected"]==1 else (82,91,104),
           "b": (25,28,34) if record["selected"]==2 else (82,91,104),
           "field":(25,28,34),"heading":(25,28,34)}
    counts={}
    for key,token in roles.items():
        x,y,w,h=rect(record,key)
        matched=pale=0
        for yy in range(int(y),int(y+h)):
            for xx in range(int(x),int(x+w)):
                rgb=rgb_at(image,xx,yy)
                matched+=near(rgb,token)
                pale+=min(rgb)>220
        counts[key]={"token":token,"matched":matched,"pale":pale}
        assert matched>=16 and pale>=16,(label,key,counts[key])
    frame_token=(241,242,244)
    _,width,height,_,_,_=image
    bands={"top":(range(width),range(2,6)),
           "bottom":(range(width),range(height-6,height-2)),
           "left":(range(2,6),range(height)),
           "right":(range(width-6,width-2),range(height))}
    edges={}
    for edge,(xs,ys) in bands.items():
        matched=total=0
        for yy in ys:
            for xx in xs:
                total+=1
                matched+=near(rgb_at(image,xx,yy),frame_token)
        edges[edge]={"matched":matched,"total":total,"token":frame_token}
        assert matched==total and total>0,(label,edge,edges[edge])
    return counts,edges

def verify_mapped_negative_controls():
    # Synthetic classifier controls only; never an actual screenshot or artifact.
    # The exact mapped validator above must reject blank/wrong token/insufficient
    # samples and an uncovered edge, while actual XWD proof remains mandatory.
    width,height=80,60
    record={"width":width,"height":height,"selected":2,
            "a":"8,8,20,6","b":"30,8,20,6","field":"8,20,32,6","heading":"8,36,32,6"}
    def make(case):
        pixels=bytearray(bytes((244,242,241,0))*(width*height))
        for key,token in (("a",(82,91,104)),("b",(25,28,34)),("field",(25,28,34)),("heading",(25,28,34))):
            x,y,w,h=map(int,rect(record,key))
            rgb=token if case!="wrong" or key!="a" else (25,28,34)
            n=0 if case=="blank" else 15 if case=="short" and key=="b" else 16
            for j in range(n):
                pos=((y+j//w)*width+x+j%w)*4
                pixels[pos:pos+4]=bytes((rgb[2],rgb[1],rgb[0],0))
        if case=="stale-right":
            pos=(height//2*width+width-3)*4
            pixels[pos:pos+4]=b"\0\0\0\0"
        return bytes(pixels),width,height,width*4,0,"little"
    validate_mapped_pixels(make("valid"),record,"synthetic-positive")
    for case in ("blank","wrong","short","stale-right"):
        try:validate_mapped_pixels(make(case),record,"synthetic-"+case)
        except AssertionError:pass
        else:raise AssertionError("synthetic negative accepted: "+case)
    print("Mapped-pixel classifier synthetic controls PASS (blank, wrong role, short count, uncovered edge rejected)",flush=True)

def capture(xid,record,label,final=False):
    require_owned_window(xid)
    expected=(int(record["width"]),int(record["height"]))
    assert geometry(xid)==expected
    assert record["layout_ok"]=="true" and record["display_scale"]==1.0
    path=OUT/(label+".xwd")
    assert not path.exists()
    cmd("xwd","-silent","-id",xid,"-out",str(path))
    image=xwd_decode(path,expected)
    counts,edges=validate_mapped_pixels(image,record,label)
    receipt={"case":label,"xid":xid,"owned_window_pid":proc.pid,"actual_x11_geometry":expected,"native_observation":record,
             "mapped_x11_token_pixels":counts,"mapped_x11_complete_edge_bands":edges,"xwd_sha256":hashlib.sha256(path.read_bytes()).hexdigest()}
    if final:
        receipt.update(png_write(image,OUT/"Blowser-native-synthetic-prototype.png"))
    print(json.dumps(receipt,sort_keys=True),flush=True)
    return receipt

def stable(r,w,h,selected=2):
    return (r["width"],r["height"]) == (w,h) and r["layout_ok"]=="true" and r["display_scale"]==1.0 and r["selected"]==selected

verify_mapped_negative_controls()

with LOG.open("x") as output:
    proc=subprocess.Popen([str(BINARY)],cwd=ROOT,stdout=output,stderr=subprocess.STDOUT)
    try:
        first=await_record(0,lambda r: stable(r,960,600,1) and r["address"]=="fixture:alpha","initial")
        # Only the actual authorized synthetic window on this private display.
        matches=cmd("xdotool","search","--onlyvisible","--name","^"+re.escape(TITLE)+"$").splitlines()
        assert len(matches)==1 and matches[0].isdigit()
        xid=matches[0]
        require_owned_window(xid)
        assert geometry(xid)==(960,600)
        cmd("xdotool","windowfocus","--sync",xid)
        assert cmd("xdotool","getwindowfocus")==xid
        capture(xid,first,"initial")
        click(xid,first,"b")
        r=await_record(first["seq"],lambda r:stable(r,960,600) and r["address"]=="fixture:bravo","real pointer selection")
        capture(xid,r,"selected-b")
        prev=r["seq"]
        click(xid,r,"field")
        r=await_record(prev,lambda r:stable(r,960,600) and r["focus"]=="address","real pointer focus")
        cmd("xdotool","key","End")
        cmd("xdotool","type","--delay","25","xyz")
        r=await_record(r["seq"],lambda r:stable(r,960,600) and r["address"]=="fixture:bravoxyz" and r["focus"]=="address","real keyboard edit")
        capture(xid,r,"keyboard-edit")
        cmd("xdotool","key","Return")
        r=await_record(r["seq"],lambda r:stable(r,960,600) and r["address"]=="fixture:bravoxyz" and r["feedback"]=="intent","real enter inert intent")
        cmd("xdotool","key","Escape")
        r=await_record(r["seq"],lambda r:stable(r,960,600) and r["address"]=="fixture:bravo" and r["feedback"]=="intent" and r["focus"]=="tab-b","real escape restore")
        capture(xid,r,"escape")
        results=[]
        for i,(w,h) in enumerate([(900,560),(840,540),(1024,620),(800,500),(960,600)],1):
            seq,gen=r["seq"],r["generation"]
            start=time.monotonic()
            cmd("xdotool","windowsize",xid,str(w),str(h))
            r=await_record(seq,lambda r:stable(r,w,h) and r["generation"]>gen and r["address"]=="fixture:bravo" and r["focus"]=="tab-b",f"settled resize {i}")
            receipt=capture(xid,r,f"settled-{i}")
            results.append({"case":receipt["case"],"seconds":round(time.monotonic()-start,3)})
        for i,(w,h) in enumerate([(920,580),(860,540),(1000,620),(820,520),(960,600)],1):
            seq,gen=r["seq"],r["generation"]
            start=time.monotonic()
            cmd("xdotool","windowsize",xid,"780","480","windowsize",xid,"880","560","windowsize",xid,str(w),str(h))
            sent=time.monotonic()-start
            r=await_record(seq,lambda r:stable(r,w,h) and r["generation"]>gen and r["address"]=="fixture:bravo" and r["focus"]=="tab-b",f"rapid resize {i}")
            receipt=capture(xid,r,f"rapid-{i}",final=i==5)
            results.append({"case":receipt["case"],"send_seconds":round(sent,3),"seconds":round(time.monotonic()-start,3)})
        click(xid,r,"finish")
        assert proc.wait(timeout=8)==0
        assert "LIVE fixture exit verified" in LOG.read_text()
        assert len(results)==10
        print(json.dumps({"scope":"live XCB native synthetic fixture under Xvfb software DPI 96; not browser engine or physical DPI qualification",
                          "settled_passed":5,"rapid_passed":5,"final_state":"fixture:bravo selected, edit restored",
                          "cases":results},sort_keys=True),flush=True)
    finally:
        if proc.poll() is None:
            proc.terminate()
            try:proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=5)
        # Preserve every raw observation, failure and capture; no cleanup/deletion.
        print(LOG.read_text(errors="replace"),flush=True)
