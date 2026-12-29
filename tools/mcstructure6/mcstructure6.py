#!/usr/bin/env python3
"""Sechs Bedrock-Exporte in ein Minecraft-Education-MakeCode-Projekt umwandeln.

Python >= 3.10, keine Zusatzpakete. Beispiele:
    python mcstructure6.py structures see
    python mcstructure6.py structures mein_haus -o haus.ts --start 100 30 -40
    python mcstructure6.py structures see --vergleich See-CodeBuilder.ts
Ein einziger Satz wird automatisch erkannt. LO LU MU MO RO RU, alternativ
OM OR UR für MO RO RU. Die gespeicherten Weltursprünge bestimmen den Abstand.
--start verschiebt den LU-Ursprung. Auch Luft wird gebaut, daher Backup nutzen.
Keine Entities, Inventare oder Block-Entity-Daten. Zweite Schicht nur mit
--nur-hauptschicht ignorieren. Unbekannte Materialien werden per fill mit
Blocknamen und Zuständen ausgegeben. Im Zielspiel auf Unterstützung prüfen.
Der Selbsttest prüft die Geometrie vor Spielphysik und Befehlsausführung.
"""
import argparse
from array import array
from itertools import permutations, product
import json
from math import prod
from pathlib import Path
import re
import struct
import sys

PARTS = "lo lu mu mo ro ru".split()
ALIASES = {"om": "mo", "or": "ro", "ur": "ru"}
MAX = 32768
DEPTHS = [None]*4 + [8,0,9,1] + [None]*4 + [2,10,3,None,None,4,5,6,7,11,None,13,12]
BASE = ["dirt","grass_block","stone","air",None,None,None,None,"sand",
        "sandstone","stone_bricks",None,None,None,None,None,"barrier",
        None,None,None,None,None,"waterlily"]
NATIVE = {("minecraft:"+name, ()): i for i,name in enumerate(BASE) if name}
NATIVE.update({("minecraft:water", (("liquid_depth",d),)):i
               for i,d in enumerate(DEPTHS) if d is not None})
NATIVE[("minecraft:structure_block", (("structure_block_type","save"),))] = 11
NATIVE[("minecraft:chest", (("minecraft:cardinal_direction","west"),))] = 15
WATER = [i for i,d in enumerate(DEPTHS) if d is not None]


class NBT:
    """Little-Endian NBT. Lange Int-Listen kompakt als Array lesen."""
    def __init__(self, path):
        self.data = memoryview(path.read_bytes())
        self.pos = 0

    def take(self, n):
        if n < 0 or self.pos+n > len(self.data):
            raise ValueError("Ungültige NBT-Länge oder Datei abgeschnitten")
        self.pos += n
        return self.data[self.pos-n:self.pos]

    def num(self, fmt):
        return struct.unpack("<"+fmt, self.take(struct.calcsize("<"+fmt)))[0]

    def string(self):
        return bytes(self.take(self.num("H"))).decode("utf8", "surrogatepass")

    def values(self, code, n):
        a = array(code)
        a.frombytes(self.take(n*a.itemsize))
        if sys.byteorder != "little":
            a.byteswap()
        return a

    def read(self, t, depth=0):
        if depth > 128:
            raise ValueError("Zu tief verschachteltes NBT")
        if 1 <= t <= 6:
            return self.num("bhiqfd"[t-1])
        if t in (7,11,12):
            return self.values({7:"b",11:"i",12:"q"}[t],self.num("i"))
        if t == 8:
            return self.string()
        if t == 9:
            kind, n = self.num("B"), self.num("i")
            if n < 0 or n > len(self.data)-self.pos:
                raise ValueError("Ungültige NBT-Liste")
            if kind == 3:
                return self.values("i", n)
            return [self.read(kind,depth+1) for _ in range(n)]
        if t == 10:
            obj = {}
            while kind := self.num("B"):
                key = self.string()
                value = self.read(kind,depth+1)
                obj[key] = bool(value) if depth and kind == 1 and value in (0,1) else value
            return obj
        raise ValueError(f"Unbekannter NBT-Typ {t}")

    def root(self):
        if self.num("B") != 10:
            raise ValueError("Bedrock .mcstructure (Little-Endian NBT) erwartet")
        self.string()
        return self.read(10)


def read_part(path, extras, ignore_second):
    root = NBT(path).root()
    dim, origin = tuple(root["size"]), tuple(root["structure_world_origin"])
    if len(dim)!=3 or len(origin)!=3 or min(dim)<=0:
        raise ValueError("Größe oder Ursprung ungültig")
    obj = root["structure"]
    layers = obj["block_indices"]
    if len(layers[0]) != prod(dim):
        raise ValueError("Anzahl der Blockindizes passt nicht zur Größe")
    if any(any(i != -1 for i in layer) for layer in layers[1:]):
        if not ignore_second:
            raise ValueError("Belegte zweite Blockschicht. Nur mit --nur-hauptschicht verwerfen.")
        print("WARNUNG: zweite Blockschicht wird verworfen",path.name)
    palette = obj["palette"]["default"]["block_palette"]
    ids = []
    for p in palette:
        name = p["name"]
        states = tuple(sorted(p.get("states",{}).items()))
        if not re.fullmatch(r"[\w.-]+:[\w./-]+",name):
            raise ValueError(f"Ungültiger Blockname {name!r}")
        key = name, states
        if name == "minecraft:structure_void":
            ids.append(-1)
        elif key in NATIVE:
            ids.append(NATIVE[key])
        else:
            ids.append(extras.setdefault(key,25+len(extras)))
    data = layers[0]
    if min(data)<-1 or max(data)>=len(ids):
        raise ValueError("Palettenindex außerhalb der Palette")
    ids.append(-1)
    return dim,origin,array("i",(ids[i] for i in data))


def boxes(mask, dim, material, axes, low, high, limit):
    """Quader in Achsenreihenfolge erweitern. 0 gesperrt, 1 Ziel, 2 übermalbar."""
    a,b,c = axes
    step = (dim[1]*dim[2],dim[2],1)
    p = [0]*3
    rows = []
    sa,sb,sc = (step[i] for i in axes)
    for z in range(low[c],high[c]+1):
        p[c] = z
        for y in range(low[b],high[b]+1):
            p[b] = y
            start = z*sc+y*sb
            line = mask[start+low[a]*sa:start+(high[a]+1)*sa:sa]
            j = line.find(1)
            while j >= 0:
                x = low[a]+j
                j = line.find(1,j+1)
                if mask[start+x*sa] != 1:
                    continue
                p[a] = x
                h = p.copy()
                volume = 1
                for axis,u,w in ((a,b,c),(b,a,c),(c,a,b)):
                    last = p[axis]
                    for edge in range(last+1,min(high[axis],last+MAX//volume-1)+1):
                        useful = False
                        base = edge*step[axis]+p[u]*step[u]
                        for v in range(p[w],h[w]+1):
                            begin = base+v*step[w]
                            face = mask[begin:begin+(h[u]-p[u]+1)*step[u]:step[u]]
                            if 0 in face:
                                break
                            useful |= 1 in face
                        else:
                            if useful:
                                last = edge
                            continue
                        break
                    h[axis] = last
                    volume *= last-p[axis]+1
                for xx in range(p[0],h[0]+1):
                    for yy in range(p[1],h[1]+1):
                        n = xx*step[0]+yy*step[1]+p[2]
                        mask[n:n+h[2]-p[2]+1] = b"\2"*(h[2]-p[2]+1)
                rows.append(p+h+[material])
                if len(rows)>=limit:
                    return rows
                j = line.find(1,h[a]+1-low[a])
    return rows


def optimize(dim,src,extras):
    used = set(src)-{-1}
    additional = [m for m in extras.values() if m in used]
    late = [m for (name,_),m in extras.items() if m in used and
            name.endswith(("torch","button","rail","flower","carpet","door",
                           "sign","ladder","vine","redstone_wire","pressure_plate","lava"))]
    order = [2,0,3,1,8,9,10,11,15,16]+[m for m in additional if m not in late]+WATER+[22]+late
    order = [m for m in order if m in used]
    # Bei vielen Materialien exakte, disjunkte Z-Läufe statt teurer Übermalung.
    if len(used)>64:
        groups = {m:[] for m in order}
        for base in range(0,len(src),dim[2]):
            x,y = divmod(base//dim[2],dim[1])
            z = 0
            while z<dim[2]:
                m = src[base+z]
                end = z+1
                while end<dim[2] and src[base+end]==m and end-z<MAX:
                    end += 1
                if m!=-1:
                    groups[m].append([x,y,z,x,y,end-1,m])
                z = end
        return [r for m in order for r in groups[m]]
    code = {m:i+1 for i,m in enumerate(order)}
    code[-1] = 0
    packed = bytes(code[m] for m in src)
    bounds = {m: [list(dim),[-1]*3] for m in order}
    for base in range(0,len(src),dim[2]):
        line = packed[base:base+dim[2]]
        x,y = divmod(base//dim[2],dim[1])
        for v in set(line)-{0}:
            low,high = bounds[order[v-1]]
            low[0] = min(low[0],x)
            low[1] = min(low[1],y)
            low[2] = min(low[2],line.find(v))
            high[0] = max(high[0],x)
            high[1] = max(high[1],y)
            high[2] = max(high[2],line.rfind(v))
    cache = {}
    def plan(seq):
        rows = []
        table = bytearray(256)
        for m in seq:
            table[code[m]] = 2
        for m in seq:
            table[code[m]] = 1
            key = bytes(table)
            if key not in cache:
                mask = bytearray(packed.translate(key))
                best = None
                for axes in permutations(range(3)):
                    trial = boxes(mask.copy(),dim,m,axes,*bounds[m],
                                  len(best) if best else len(src)+1)
                    if best is None or len(trial)<len(best):
                        best = trial
                    if len(best)==1:
                        break
                cache[key] = best
            rows.extend(cache[key])
            table[code[m]] = 0
        return rows
    result = plan(order)
    if 1 in used and 3 in used:
        swapped = [3 if m==1 else 1 if m==3 else m for m in order]
        other = plan(swapped)
        if len(other)<len(result):
            result = other
    return result


def individual_barriers(rows, dim, src):
    """Bau und Reparatur setzen jede Barriere mit genau einem setblock."""
    emitted = False
    for row in rows:
        if row[6] != 16:
            yield row
        elif not emitted:
            # Optimierte Quader können später übermalte Positionen enthalten.
            # Für die separate Reparatur nur echte Barrieren übernehmen.
            emitted = True
            for index, material in enumerate(src):
                if material == 16:
                    xy, z = divmod(index, dim[2])
                    x, y = divmod(xy, dim[1])
                    yield [x, y, z, x, y, z, 16]


def water_phase(row, base, index):
    """Pro 8×8×8-Zelle frühere Wasserquader nach Material sammeln."""
    axes = [range(row[k] // 8, row[k+3] // 8 + 1) for k in range(3)]
    cells = [index.setdefault(pos, {}) for pos in product(*axes)]
    material = row[6]
    phase = base
    seen = set()
    for cell in cells:
        for other, candidates in cell.items():
            if other == material:
                continue
            for previous in candidates:
                if previous in seen:
                    continue
                seen.add(previous)
                if all(row[k] <= previous[k+3] and previous[k] <= row[k+3]
                       for k in range(3)):
                    phase = max(phase, previous[7] + 1)
    entry = (*row, phase)
    for cell in cells:
        cell.setdefault(material, []).append(entry)
    return phase


def phases(rows,dim,src,offset):
    # Gleiche Füllungen dürfen sich überlappen. Unterschiedliche Wasserzustände
    # erhalten bei Überschneidung eine feste Reihenfolge.
    last = None
    level = -1
    out = []
    for r in individual_barriers(rows, dim, src):
        m = r[6]
        key = 4 if m in WATER else m
        if key!=last:
            base = level+1
            water_index = {}
            last = key
        phase = water_phase(r, base, water_index) if key == 4 else base
        level = max(level,phase)
        out.append(r+[phase])
    out.sort(key=lambda r:r[7])
    sim = array("i",[-1])*len(src)
    for r in out:
        if not all(0<=r[k]<=r[k+3]<dim[k] for k in range(3)) or prod(
                r[k+3]-r[k]+1 for k in range(3))>MAX:
            raise ValueError("Ungültiger Füllbereich")
        line = array("i",[r[6]])*(r[5]-r[2]+1)
        for x in range(r[0],r[3]+1):
            for y in range(r[1],r[4]+1):
                n = (x*dim[1]+y)*dim[2]+r[2]
                sim[n:n+len(line)] = line
        for k in range(6):
            r[k] += offset[k%3]
    if sim!=src:
        raise ValueError("Selbsttest fehlgeschlagen: abweichende Blockdaten")
    return out


def discover(folder,name):
    sets = {}
    for p in folder.iterdir():
        if not p.is_file() or p.suffix.lower()!=".mcstructure":
            continue
        stem,_,loc = p.stem.rpartition("_")
        loc = ALIASES.get(loc.lower(),loc.lower())
        if stem and loc in PARTS and (not name or stem.casefold()==name.casefold()):
            files = sets.setdefault(stem,{})
            if loc in files:
                raise ValueError(f"Doppelte Lage {stem}_{loc}")
            files[loc] = p
    if len(sets)!=1:
        raise ValueError("Genau einen Strukturnamen angeben. Gefunden: "+", ".join(sets))
    name,files = next(iter(sets.items()))
    missing = [k for k in PARTS if k not in files]
    if missing:
        raise ValueError("Fehlende Lagen: "+", ".join(missing))
    return name,files


NATIVE_TS = '''// Materialnummern 0 bis 24 entsprechen der ursprünglichen Palette.
// Strukturblock und Truhe als native Blockwerte statt gequoteter Zustandsbefehle.
const material: number[] = [DIRT, GRASS, STONE, AIR, blocks.blockWithData(WATER,8), WATER,
    blocks.blockWithData(WATER,9), blocks.blockWithData(WATER,1), SAND, SANDSTONE,
    98, blocks.blockWithData(252,1), blocks.blockWithData(WATER,2), blocks.blockWithData(WATER,10),
    blocks.blockWithData(WATER,3), blocks.blockWithData(54,4), -1,
    blocks.blockWithData(WATER,4), blocks.blockWithData(WATER,5), blocks.blockWithData(WATER,6),
    blocks.blockWithData(WATER,7), blocks.blockWithData(WATER,11), 111,
    blocks.blockWithData(WATER,13), blocks.blockWithData(WATER,12)]

function fuelleZeile(r: number[]) {
    // MakeCode interpretiert die Bedrock-ID 416 als Pferderüstung.
    if (r[6] == 16) {
        player.execute("setblock " + (startX+r[0]) + " " + (startY+r[1]) + " " + (startZ+r[2]) + " minecraft:barrier")
        return
    }
    blocks.fill(material[r[6]], world(startX+r[0],startY+r[1],startZ+r[2]), world(startX+r[3],startY+r[4],startZ+r[5]), FillOperation.Replace)
}

'''

RUN_TS = '''function baueAbschnitt(name: string, daten: number[][]) {
    player.say(name + ": Start (" + daten.length + " Fills, max. " + parallelAnzahl + " parallel)")
    let gesendet = 0
\x20\x20\x20\x20
    let erster = 0
    while (erster < daten.length) {
        let ende = erster + 1
        while (ende < daten.length && daten[ende][7] == daten[erster][7]) {
            ende++
        }
        // Gleiche Bauphase in parallelen Aufgaben verarbeiten; anschließend Barriere.
        let naechster = erster
        let fertig = 0
        let aufgaben = Math.min(parallelAnzahl, ende - erster)
        for (let k = 0; k < aufgaben; k++) {
            loops.runInBackground(function () {
                while (naechster < ende) {
                    let i = naechster
                    naechster++
                    fuelleZeile(daten[i])
                    gesendet++
                    if (gesendet == 1 || gesendet % 5 == 0) {
                        player.say(name + ": " + gesendet + "/" + daten.length + " gesendet")
                    }
                    if (pauseMs > 0) loops.pause(pauseMs)
                }
                fertig++
            })
        }
        // Keine andere Bauphase starten, bis alle Fills dieser Gruppe zurück sind.
        while (fertig < aufgaben) {
            loops.pause(10)
        }
        erster = ende
    }
    player.say(name + ": Fertig (" + gesendet + " gesendet, Ergebnis prüfen)")
}

function baue_lo() {
    baueAbschnitt("@NAME@_lo", DATEN_LO)
}

player.onChat("bauen_lo", function () {
    if (aktiv) {
        player.say("Es läuft bereits ein Bauvorgang!")
        return
    }
    aktiv = true
    baue_lo()
    aktiv = false
})

function baue_lu() {
    baueAbschnitt("@NAME@_lu", DATEN_LU)
}

player.onChat("bauen_lu", function () {
    if (aktiv) {
        player.say("Es läuft bereits ein Bauvorgang!")
        return
    }
    aktiv = true
    baue_lu()
    aktiv = false
})

function baue_mu() {
    baueAbschnitt("@NAME@_mu", DATEN_MU)
}

player.onChat("bauen_mu", function () {
    if (aktiv) {
        player.say("Es läuft bereits ein Bauvorgang!")
        return
    }
    aktiv = true
    baue_mu()
    aktiv = false
})

function baue_mo() {
    baueAbschnitt("@NAME@_mo", DATEN_MO)
}

player.onChat("bauen_mo", function () {
    if (aktiv) {
        player.say("Es läuft bereits ein Bauvorgang!")
        return
    }
    aktiv = true
    baue_mo()
    aktiv = false
})

function baue_ro() {
    baueAbschnitt("@NAME@_ro", DATEN_RO)
}

player.onChat("bauen_ro", function () {
    if (aktiv) {
        player.say("Es läuft bereits ein Bauvorgang!")
        return
    }
    aktiv = true
    baue_ro()
    aktiv = false
})

function baue_ru() {
    baueAbschnitt("@NAME@_ru", DATEN_RU)
}

player.onChat("bauen_ru", function () {
    if (aktiv) {
        player.say("Es läuft bereits ein Bauvorgang!")
        return
    }
    aktiv = true
    baue_ru()
    aktiv = false
})

// Übergeordnete Methode: ruft alle 6 Baumethoden nacheinander auf
function baue_alle() {
    player.say("Starte Gesamtprojekt (6 Abschnitte)...")
    baue_lo()
    loops.pause(10)
    baue_lu()
    loops.pause(10)
    baue_mu()
    loops.pause(10)
    baue_mo()
    loops.pause(10)
    baue_ro()
    loops.pause(10)
    baue_ru()
    loops.pause(10)
    player.say("Gesamtprojekt fertig: 6/6 Abschnitte gesendet - Ergebnis prüfen.")
}

player.onChat("bauen_alle", function () {
    if (aktiv) {
        player.say("Es läuft bereits ein Bauvorgang!")
        return
    }
    aktiv = true
    baue_alle()
    aktiv = false
})
'''

BARRIER_TS = '''
player.onChat("@NAME@_barriere", function () {
    if (aktiv) return
    aktiv = true
    for (let r of DATEN_MU) {
        if (r[6] == 16) fuelleZeile(r)
    }
    player.say("Barriere gesendet")
    aktiv = false
})
'''

def crlf(s):
    # Die getestete MakeCode-Vorlage verwendet zwei verschiedene Zeilenenden.
    return s.replace("\n","\r\n")


def render(name,parts,origin,start,top,extras):
    names = ", ".join(name+"_"+k for k in PARTS)
    out = crlf(f"""// Generiert aus den 6 .mcstructure-Dateien: {names}
// Originalblockdaten, ohne Entities und Block-Entity-NBT (z.B. Truheninhalte/Strukturblock-Metadaten).
// Achtung: baut auch die gespeicherten Luftbereiche bis Y={top} nach. Nur in einer gesicherten Welt testen.
// Relativer Bezugspunkt: ursprünglicher Ursprung von {name}_lu {origin}.
// Jede Zeile: x1, y1, z1, x2, y2, z2, Materialnummer.
""")
    out += """// Spalte 8: Bauphase. Nur voneinander unabhängige Füllungen laufen gleichzeitig.
// Wasserzustände können sich durch die Spielphysik ändern.
"""
    out += crlf(f"""let startX = {start[0]}
let startY = {start[1]}
let startZ = {start[2]}
let pauseMs = 0
let parallelAnzahl = 6
let aktiv = false

""")
    for k,rows in parts.items():
        out += f"const DATEN_{k.upper()}: number[][] = [\n"
        out += ",\n".join("    ["+",".join(map(str,r))+"]" for r in rows)+"\n]\n\n"
    native = NATIVE_TS
    if extras:
        specs = []
        for name_id,states in extras:
            spec = name_id
            if states:
                spec += " ["+",".join(json.dumps(k)+"="+json.dumps(v) for k,v in states)+"]"
            specs.append(spec)
        out += "// Zusätzliche Blocknamen und Zustände in Minecraft Education prüfen.\n"
        out += "const extra: string[] = "+json.dumps(specs,indent=4)+"\n\n"
        native = native.replace("    blocks.fill(",'''    if (r[6] >= 25) {
        player.execute("fill " + (startX+r[0]) + " " + (startY+r[1]) + " " + (startZ+r[2]) + " " + (startX+r[3]) + " " + (startY+r[4]) + " " + (startZ+r[5]) + " " + extra[r[6]-25])
        return
    }
    blocks.fill(''')
    out += native + crlf(RUN_TS.replace("@NAME@",name))
    locations = [k for k,rows in parts.items() if any(r[6]==16 for r in rows)]
    if locations:
        loop = BARRIER_TS[BARRIER_TS.index("    for "):BARRIER_TS.index("    player.say")]
        command = re.sub("[^a-z0-9_]+","_",name.lower()).strip("_") or "struktur"
        out += BARRIER_TS.replace(loop,"".join(loop.replace("DATEN_MU","DATEN_"+k.upper())
                                               for k in locations)).replace("@NAME@",command)
    return out.encode("utf8")


def convert(args):
    name,files = discover(args.ordner,args.name)
    if not re.fullmatch(r"[\w .()-]+",name):
        raise ValueError("Für den Namen bitte Buchstaben, Zahlen, Leerzeichen, . _ - oder Klammern verwenden.")
    dest = args.output or Path(name+"-CodeBuilder.ts")
    if dest.suffix.lower()!=".ts":
        raise ValueError("Ausgabe muss auf .ts enden")
    if args.vergleich and args.vergleich.resolve()==dest.resolve():
        raise ValueError("Eine andere Ausgabedatei als die Referenz wählen (-o)")
    if dest.exists() and not args.force:
        raise ValueError(f"{dest} existiert bereits. Andere Ausgabe wählen oder --force verwenden.")
    extras,inputs,parts = {},{},{}
    for k in PARTS:
        try:
            inputs[k] = read_part(files[k],extras,args.nur_hauptschicht)
        except (ValueError,TypeError,KeyError,IndexError,struct.error) as exc:
            raise ValueError(f"{files[k]}: {exc}") from exc
    origin = inputs["lu"][1]
    start = tuple(args.start or origin)
    top = max(o[1]+d[1]-1 for d,o,_ in inputs.values())+start[1]-origin[1]
    total = 0
    for k,(dim,o,src) in inputs.items():
        for other in parts:
            d,b,_ = inputs[other]
            if all(o[i]<b[i]+d[i] and b[i]<o[i]+dim[i] for i in range(3)):
                raise ValueError(f"{k} und {other} überlappen sich. Export-Ursprünge prüfen.")
        offset = tuple(a-b for a,b in zip(o,origin))
        parts[k] = phases(optimize(dim,src,extras),dim,src,offset)
        total += len(src)
        print(f"{k.upper()}: {len(parts[k])} Befehle, {len(src)} Positionen geprüft",flush=True)
    data = render(name,parts,origin,start,top,extras)
    if extras:
        print(f"Hinweis: {len(extras)} weitere Materialien über fill. Im Spiel prüfen.")
        if any(states for _,states in extras):
            print("WARNUNG: Blockzustände im Textbefehl können in Code Builder Syntaxfehler auslösen.")
    if args.vergleich:
        ref = args.vergleich.read_bytes()
        if data != ref:
            pos = next((i for i,(a,b) in enumerate(zip(data,ref)) if a!=b),min(len(data),len(ref)))
            raise ValueError(f"Abweichung zur Referenz ab Byte {pos}. Keine Datei geschrieben.")
        print("Vergleich bestanden: byteidentisch.")
    with dest.open("wb" if args.force else "xb") as f:
        f.write(data)
    print(f"{dest.resolve()} | {sum(map(len,parts.values()))} Befehle | {total} Positionen")
    print("Achtung: Gespeicherte Luft überschreibt Blöcke. Vor dem Bau Welt sichern.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("ordner",type=Path,nargs="?",default=Path.cwd())
    cli.add_argument("name",nargs="?",help="gemeinsamer Dateiname ohne Lage und Endung")
    cli.add_argument("-o","--output",type=Path,help="Zielpfad .ts")
    cli.add_argument("--start",type=int,nargs=3,metavar=("X","Y","Z"),help="neuer LU-Ursprung")
    cli.add_argument("--vergleich",type=Path,help="Ausgabe byteweise gegen Referenz prüfen")
    cli.add_argument("--force",action="store_true",help="vorhandene Zieldatei überschreiben")
    cli.add_argument("--nur-hauptschicht",action="store_true",help="zweite Blockschicht bewusst verwerfen")
    try:
        convert(cli.parse_args())
    except (OSError,ValueError,OverflowError) as exc:
        cli.error(str(exc))
