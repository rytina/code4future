// Führt generiertes MakeCode-TypeScript mit einer kleinen In-Memory-Welt aus.
// Keine Minecraft-Physik, Netzwerk-, Chunk- oder echten Nebenläufigkeitstests.
"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const { stripTypeScriptTypes } = require("node:module");

const script = stripTypeScriptTypes(fs.readFileSync(process.argv[2], "utf8"));
const scenario = JSON.parse(fs.readFileSync(process.argv[3], "utf8"));
const marker = "minecraft:gold_block";
const key = (x, y, z) => [x, y, z].join(",");
const expectedParts = Object.fromEntries(
    Object.entries(scenario.parts).map(([part, { origin, material }]) => {
        const [x, y, z] = origin;
        // Fixture: Material, Material, Struktur-Lücke, gespeicherte Luft.
        return [part, new Map([
            [key(x, y, z), material],
            [key(x, y, z + 1), material],
            [key(x, y, z + 3), "minecraft:air"],
        ])];
    })
);
const expectedAll = new Map(Object.values(expectedParts).flatMap(part => [...part]));
const barriers = new Map([...expectedAll].filter(([, value]) => value === "minecraft:barrier"));
const allKeys = [...expectedAll.keys()].map(k => k.split(",").map(Number));
const lows = [0, 1, 2].map(axis => Math.min(...allKeys.map(p => p[axis])) - 1);
const highs = [0, 1, 2].map(axis => Math.max(...allKeys.map(p => p[axis])) + 1);
const initial = new Map();
for (let x = lows[0]; x <= highs[0]; x++)
    for (let y = lows[1]; y <= highs[1]; y++)
        for (let z = lows[2]; z <= highs[2]; z++)
            initial.set(key(x, y, z), marker);

let worldState = new Map(initial);
let written = new Set();
let allowed;
const messages = [];
const handlers = new Map();
const tasks = [];

function setBlock(pos, type) {
    assert.equal(pos.length, 3);
    assert.ok(pos.every(Number.isInteger), "Ungültige Weltkoordinate");
    const k = key(...pos);
    // Auch vorübergehende Schreibzugriffe außerhalb des erlaubten Bereichs sind Fehler.
    assert.ok(allowed.has(k), "Unerlaubter Schreibzugriff bei " + k);
    assert.ok(worldState.has(k), "Koordinate außerhalb der Testwelt");
    worldState.set(k, type);
    written.add(k);
}

function fill(type, a, b) {
    for (let x = Math.min(a[0], b[0]); x <= Math.max(a[0], b[0]); x++)
        for (let y = Math.min(a[1], b[1]); y <= Math.max(a[1], b[1]); y++)
            for (let z = Math.min(a[2], b[2]); z <= Math.max(a[2], b[2]); z++)
                setBlock([x, y, z], type);
}

const context = vm.createContext({
    DIRT: "minecraft:dirt", GRASS: "minecraft:grass_block", STONE: "minecraft:stone",
    AIR: "minecraft:air", WATER: "minecraft:water", SAND: "minecraft:sand",
    SANDSTONE: "minecraft:sandstone",
    world: (x, y, z) => [x, y, z],
    FillOperation: { Replace: "replace" },
    blocks: {
        blockWithData: (block, data) => block + ":" + data,
        fill: (type, a, b, mode) => {
            assert.equal(mode, "replace");
            fill(type, a, b);
        },
    },
    player: {
        say: text => messages.push(text),
        onChat: (command, handler) => {
            assert.ok(!handlers.has(command), "Doppelter Chatbefehl");
            handlers.set(command, handler);
        },
        execute: command => {
            const words = command.split(" ");
            if (words[0] === "setblock" && words.length === 5) {
                setBlock(words.slice(1, 4).map(Number), words[4]);
            } else if (words[0] === "fill" && words.length >= 8) {
                const spec = words.slice(7).join(" ");
                const match = /^([\w.-]+:[\w./-]+)(?: (\[.*\]))?$/.exec(spec);
                assert.ok(match, "Ungültige Blockangabe: " + spec);
                if (match[2]) {
                    // Ältere Befehlsgrammatik: JSON-artige Zustände mit Doppelpunkt.
                    // "=" statt ":" muss wie in Code Builder abgelehnt werden.
                    const states = JSON.parse("{" + match[2].slice(1, -1) + "}");
                    for (const value of Object.values(states))
                        assert.ok(typeof value === "string" || typeof value === "boolean"
                            || Number.isInteger(value), "Ungültiger Blockzustand");
                }
                fill(spec, words.slice(1, 4).map(Number), words.slice(4, 7).map(Number));
            } else {
                assert.fail("Nicht modellierter Befehl: " + command);
            }
        },
    },
    loops: {
        runInBackground: task => tasks.push(task),
        // Kooperative Aufgaben deterministisch abarbeiten, nicht echte Minecraft-Nebenläufigkeit.
        pause: () => { if (tasks.length) tasks.shift()(); },
    },
    invoke: command => handlers.get(command)(),
});
vm.runInContext(script, context, { timeout: 5000 });

function run(command, expectedWrites) {
    allowed = expectedWrites;
    written = new Set();
    vm.runInContext("invoke(" + JSON.stringify(command) + ")", context, { timeout: 5000 });
    assert.equal(tasks.length, 0, "Offene Hintergrundaufgaben");
    assert.deepEqual(written, new Set(expectedWrites.keys()), "Fehlende oder zusätzliche Schreibzugriffe");
}
function assertWorld(expected) {
    const target = new Map(initial);
    for (const [k, v] of expected) target.set(k, v);
    assert.deepEqual(worldState, target, "Änderung an ausgelassenen Bereichen, Lücken oder Sollblöcken");
}

const expectedCommands = [...Object.keys(expectedParts).map(k => "bauen_" + k), "bauen_alle"];
if (barriers.size) expectedCommands.push(scenario.name + "_barriere");
assert.deepEqual([...handlers.keys()].sort(), expectedCommands.sort());

// Jeder Einzelbefehl darf ausschließlich seinen eigenen Abschnitt verändern.
for (const [part, expected] of Object.entries(expectedParts)) {
    worldState = new Map(initial);
    run("bauen_" + part, expected);
    assertWorld(expected);
}

// Gesamtbau muss ausschließlich die exportierten Blöcke schreiben und exakt zählen.
worldState = new Map(initial);
run("bauen_alle", expectedAll);
assertWorld(expectedAll);
const count = Object.keys(expectedParts).length;
assert.ok(messages.some(text => text.includes("Gesamtprojekt fertig: " + count + "/" + count)));

// Wiederholen darf dieselbe Welt nicht anders verändern.
run("bauen_alle", expectedAll);
assertWorld(expectedAll);

// Reparatur setzt ausschließlich die Barrieren neu, auch bei ausgelassenen Abschnitten.
if (barriers.size) {
    for (const k of barriers.keys()) worldState.set(k, marker);
    run(scenario.name + "_barriere", barriers);
    assertWorld(expectedAll);
}
console.log("MakeCode-Modell geprüft: " + count + " Abschnitte; " + initial.size + " Kontrollpositionen");
