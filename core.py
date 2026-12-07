import csv
from collections import Counter
from datetime import datetime
FIELDS = ('hora','protocolo','origem','destino','porta_origem','porta_destino','bytes')

def demo(i):
    p = ('TCP','UDP','ICMP')[i%3]
    return (datetime.now().strftime('%H:%M:%S'),p,'192.0.2.10','198.51.100.20', 50000+i%1000 if p!='ICMP' else '', {'TCP':443,'UDP':53,'ICMP':''}[p], {'TCP':120,'UDP':80,'ICMP':64}[p])

def decode(pkt):
    from scapy.all import IP, IPv6, TCP, UDP, ICMP
    ip = pkt.getlayer(IP) or pkt.getlayer(IPv6)
    if ip is None: return None
    p = 'TCP' if TCP in pkt else 'UDP' if UDP in pkt else 'ICMP' if ICMP in pkt else 'OUTROS'
    layer = pkt[TCP] if p=='TCP' else pkt[UDP] if p=='UDP' else None
    return (datetime.fromtimestamp(float(pkt.time)).strftime('%H:%M:%S'),p,ip.src,ip.dst,layer.sport if layer else '',layer.dport if layer else '',len(pkt))

def filtered(rows, protocol):
    return [r for r in rows if protocol=='TODOS' or r[1]==protocol]

def stats(rows):
    return Counter(r[1] for r in rows),sum(r[6] for r in rows)

def export(path, rows):
    with open(path,'w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f,delimiter=';'); w.writerow(FIELDS); w.writerows(rows)
