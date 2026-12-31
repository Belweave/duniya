#!/usr/bin/env python3
"""Plant one fault at a time in pkg/sound, and in the way to the device in pkg/host, and show that the named test catches it, for the reason named.

Run from the repository root:  python3 pkg/sound/tools/plant.py [WORD]
With WORD, only the plants whose name contains it are run. What "caught" means is in pkg/phys/tools/planting.py, which runs
them. The last line is `planted=N caught=N survived=0` when every fault was caught; the tree is left as it was. No sound is made.
"""
import contextlib, os, re, sys

sys.dont_write_bytecode = True  # leave no __pycache__ in the tree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "phys", "tools"))
import planting

NEAREST = "a sound is heard by the nearest of several who listen, from their side, and no louder for the others"
EXACT = "a sound starts on its exact sample and comes out as it went in"
CUT = "rendering does not depend on how time is cut"
LOUD = "sixty-four loud voices never clip"
FADER = "no fader can lift the end over the limiter"
CLICKS = "moving, stopping, stealing and changing pitch make no clicks"
GIVE_WAY = "the quietest voices give way and loops come back"
TIES = "tied voices leave room for a higher priority voice"
DUCKS = "speech ducks music, solo and mute silence the rest"
TWICE = "a bus goes down under two others by the most that one of them asks, comes back as the one that pushed it says, and comes up when it is let go of"
HALL = "walking into a hall brings its reverb"
ZEROS = "where nothing plays, and long after the last sound, every sample is exactly 0"
PITCH = "a room rings at its own pitch from its first moment, at the start and on the way from one to the next"
RESTS = "a room that has rung out rests, and rings again at the next sound"
FRUGAL = "a block asks for no memory: when a voice starts, when one is stolen, and when rooms are chosen"
NAN = "a place that is not a number is not heard, and the mix goes on"
WALL = "a wall takes the highs first, and what it muffled comes back when it opens"
OLD_NAME = "a voice that has ended cannot be spoken to by its old name"
NOTCH = "the notch of the outer ear climbs with the sound"
EARS = "two ears hear a sound from the side at different times and levels"
BEHIND = "behind is told from ahead, above from level"
ALONE = "each thing that can click is tried alone, where the wave is high: begin inside a sound, stop, pause, jump away, give way"
CIRCLE = "a sound that circles over the head never clicks"
DECAY = "reverb decays in the time asked for"
SHORT_WAY = "the short way through the limiter gives the bits of the long one"
LUFS = "loudness follows the standard"
FAULTS = "faults are found where they are"
ONSETS = "onsets land on the hits"
WAV = "wav files survive the round trip in every format"
BROKEN = "broken wav files are refused with a reason"
RISES = "a rising tone draws a rising line"
BUDGET = "heap_budget_exceeded"

# (what the fault is, file, text to find, text to put, the test that must catch it, why it fails)
QOA = "qoa keeps a sound close at a fifth of the size, and one hash on every kind of machine"
LOOPED = "a loop keeps its ends, and what is silent stays zeros"
SHORT = "a packed sound that is cut short anywhere is refused in words, and none asks for more memory than its bytes can fill"
DIAL = "a dial turns up and down whoever says it, those that play already too, and nobody else; nothing clicks, and one that nobody touched changes no sample"

LONG_WHOLE = "a long sound comes out as the same file held whole"
LONG_GAP = "a part that does not come is a silence without a click; a broadcast is then where it would be, a record where it stopped"
LONG_QUIET = "who is not heard wants nothing, and all that is read has one store"
LONG_BAD = "a damaged part is a silence that is counted, and what is no long sound is refused in words"
LONG_FRUGAL = "bringing a part and mixing it ask for no memory"
LONG_MANY = "twenty that are heard at once do not read one another's parts away: each part is brought once"
PLANTS = [
    ("a long sound: a part is looked for one sample too far on", "long.blood", "let there = unwound(m.kept, c, frames, s.looped, s.round, false, base - 1,", "let there = unwound(m.kept, c, frames, s.looped, s.round, false, base,", LONG_WHOLE, "the two differ by"),
    ("a long sound: its last sample rings on", "long.blood", "{ (frames.to_i64() - base) << 32 }", "{ (frames.to_i64() + 9 - base) << 32 }", LONG_WHOLE, "the two differ by"),
    ("a long sound: where the next part is not there it is cut off", "long.blood", "if after { 1.0f32 } else { 0.0 }", "if after { 1.0f32 } else { 1.0 }", LONG_GAP, "steepest"),
    ("a long sound: a record goes on while nothing of it is there", "long.blood", "        if !s.timed { return true }\n", "", LONG_GAP, "as_whole > 0.1"),
    ("a long sound: one that nobody hears is read all the same", "long.blood", "(s.gain > 0.0 || s.gain_to > 0.0) && (s.chosen", "(true || s.gain_to > 0.0) && (s.chosen", LONG_QUIET, "fed(mut m, b) == 0"),
    ("a long sound: a damaged part is played as it came", "long.blood", "    if !good {\n", "    if false {\n", LONG_BAD, ""),
    ("a long sound: all that come share as much room as eight want", "long.blood", "if !spare && m.kept.len() < KEEPS_MOST {", "if !spare && m.kept.len() < KEEPS {", LONG_MANY, ""),
    ("a dial clicks when it is turned", "mix.blood", "let gain0 = s.gain * s.live * s.leased * dial.was", "let gain0 = s.gain * s.live * s.leased * dial.now", DIAL, ""),
    ("a dial turns the bus with it", "mix.blood", "    let dial = m.dials[s.dial]\n", "    let dial = m.dials[m.dials.len() - 1]\n", DIAL, ""),
    ("of several who listen the first is asked for every sound", "mixer.blood", "if d < near { near = d; out = l }", "if d < near { near = d }", NEAREST, "sound.hum_for at"),
    ("the mix goes on with the first alone", "mix.blood", "if m.slots[i].placed && !m.others.is_empty() {", "if m.slots[i].placed && m.others.len() > 90 {", NEAREST, "hum_for(2) == near"),
    ("a packed sound is guessed a hair otherwise", "qoa.blood", "let d = residual >> 4", "let d = residual >> 5", QOA, "hashes"),
    ("how a sound loops is lost in the packing", "qoa.blood", 'b.push_str("LOOP")', 'b.push_str("loop")', LOOPED, "q.loop_start == 11"),
    ("a packed sound that ends early is a shorter one", "qoa.blood", 'if more == 0 { return .Err(', 'if more == 0 { u.whole = true; break }\n        if more == 0 { return .Err(', SHORT, ""),
    ("a sound starts with its block, not on its sample", "mix.blood",
     "let lead = if s.start > m.now { s.start - m.now } else { 0 }", "let lead = 0 * s.start", EXACT, "(o.l[1000 + LOOKAHEAD + i] - v[i]).abs()"),
    ("every call begins a new block and drops what was left of the last", "mix.blood",
     "    let at: u64 = 0\n    while at < out.len() {\n        if m.spare_used", "    let at: u64 = 0\n    m.spare_used = BLOCK * 2\n    while at < out.len() {\n        if m.spare_used", CUT, "x[k] == y[k]"),
    ("there is no limiter at the end", "mix.blood", "    if i == 0 { m.guard.run(mut l, mut r) }\n", "", LOUD, "q.peak_db <= -0.99"),
    ("the limiter comes before the last fader", "mix.blood",
     "    if g0 != 1.0 || d != 0.0 { fade(g0, d, mut l, mut r) }\n", "    if i == 0 { m.guard.run(mut l, mut r) }\n    if g0 != 1.0 || d != 0.0 { fade(g0, d, mut l, mut r) }\n    if i == 0 {\n        m.nodes[0].l = move l\n        m.nodes[0].r = move r\n        return\n    }\n", FADER, "q.peak_db"),
    ("the limiter's short way lets a sample over", "fx.blood", "    over >> 31 == 0 && other == 0", "    other == 0", SHORT_WAY, "l == p && r == q"),
    ("a voice that starts in the middle of its sound is not faded in", "mixer.blood",
     "    if (p.from > 0.0 || gone > 0) && p.fade_in <= 0.0 { s.gain = 0.0 }\n", "", ALONE, "begin.0 == 0"),
    ("a voice that is stopped is cut", "mixer.blood", "    m.slots[i].ending = true\n", "    m.slots[i].on = false\n", ALONE, "stop.0 == 0"),
    ("a voice's gain jumps at the edge of a block", "mix.blood",
     "let (e0, e1) = (if s.fresh { s.now } else { s.was }, s.now)", "let (e0, e1) = (s.now, s.now)", ALONE, "jump.0 == 0"),
    ("a voice that gives way is cut", "mix.blood", "std.f32.max(s.live - 0.5, 0.0) }\n    let gain1", "0.0 }\n    gain0 = gain0 * s.live\n    let gain1", ALONE, "pause.0 == 0"),
    ("a new pitch forgets where between two samples the voice was", "mix.blood",
     "        s.pos = p\n", "        s.pos = p >> 38 << 38\n", CLICKS, "q.problems() == \"\""),
    ("a voice that gives way does not come back", "mix.blood",
     "s.live = if s.chosen { std.f32.min(s.live + 0.5, 1.0) }", "s.live = if s.chosen && s.live > 0.0 { std.f32.min(s.live + 0.5, 1.0) }", GIVE_WAY, "m.playing(far)"),
    ("priority does not count", "mix.blood", "to_db(level) + s.priority * 0.6", "to_db(level) + s.priority * 0.0", GIVE_WAY, "m.slots[loud.slot.to_u64()].live == 1.0"),
    ("voices that are equal are all let in", "mix.blood", "m.slots[i].score == bar && ties > 0\n        if m.slots[i].chosen { ties -= 1 }", "m.slots[i].score == bar\n        if m.slots[i].chosen { ties -= 0 }", TIES, "m.slots[second.slot.to_u64()].live == 0.0"),
    ("speech does not duck music", "mix.blood", "{ goal = d.amount_db; most = k }", "{ goal = 0.0; most = k }", DUCKS, "drop > 7.0"),
    ("two that push push it twice as far", "mix.blood", "if on && d.amount_db > goal { goal = d.amount_db;", "if on { goal += d.amount_db;", TWICE, "both"),
    ("the first says how fast it comes back, whoever pushed", "mix.blood", "std.num.min(m.nodes[i].pusher, ", "std.num.min(1, ", TWICE, "under one of both"),
    ("one that is let go of while it is down stays down", "mix.blood", "    } else if hold > 0.0 {", "    } else if hold > 1000.0 {", TWICE, "let go"),
    ("a bus may be ducked by one that it ducks", "mixer.blood", "        if next == n { return false }\n", "        if next == n { return true }\n", DUCKS, "!m.duck(SPEECH"),
    ("rooms are chosen once and never again", "mix.blood", "    if m.room_age % 8 == 0 { m.choose_rooms(m.now == 0) }\n", "", HALL, "tail[1] > tail[0] * 8.0"),
    ("a room that rests never wakes", "mix.blood", "let out = m.nodes[i].idle > 64", "let out = m.nodes[i].stale || m.nodes[i].idle > 64", RESTS, "!m.nodes[ROOM_A].stale"),
    ("reverb rings half as long as asked", "fx.blood", "std.f32.exp(-6.9077553 * d / (lo * SR))", "std.f32.exp(-13.8 * d / (lo * SR))", DECAY, "drop > 26.0"),
    ("the list of scores is made anew in every block", "mix.blood", "    m.scores.clear()\n", "    m.scores = []\n", FRUGAL, BUDGET),
    ("choosing the rooms makes a list, as it did in Bones", "mix.blood",
     "    let left: f32 = 1.0\n    let best", "    let done: Vec<bool> = Vec.filled(m.zones.len(), false)\n    let left: f32 = if done.len() > 99 { 0.5 } else { 1.0 }\n    let best", FRUGAL, BUDGET),
    ("starting a voice asks for memory", "mixer.blood",
     "    let s = q\n    if s.bus", "    let s = q\n    let more: Vec<f32> = Vec.filled(HISTORY, 0.0f32)\n    if more.len() == 0 { return Voice {} }\n    if s.bus", FRUGAL, BUDGET),
    ("a place that is not a number goes into the mix", "mix.blood", "    if !q.is_sane() { q = Ears { dl: s.now.dl, dr: s.now.dr } }\n", "", NAN, "a.l[i] == b.l[i + 9600]"),
    ("a reverb glides to the lengths of the room it takes on, as it did in Bones", "mix.blood", "            if taken[j] { m.nodes[ROOM_A + j].fx[0].begin() }\n", "            if taken[j] && m.zones.len() > 99 { m.nodes[ROOM_A + j].fx[0].begin() }\n", PITCH, "off_its_room(m) < 1.0"),
    ("silence is not zeros", "mix.blood", "if x.abs() < 1.0e-9 { 0.0 } else { x }", "x", ZEROS, "v == 0.0"),
    ("a wall takes all pitches alike", "space.blood", " * std.f32.exp2(-5.0 * shut)", "", WALL, "high[0] - high[1] > low[0] - low[1] + 20.0"),
    ("what was muffled once stays so", "mixer.blood", "block = block.clamp(0.0, 1.0)", "block = std.f32.max(block.clamp(0.0, 1.0), m.slots[v.slot.to_u64()].block)", WALL, "(low[2] - low[0]).abs() < 0.2"),
    ("an old name reaches the voice that has the slot now", "mixer.blood", " && m.slots[v.slot.to_u64()].gen == v.gen", "", OLD_NAME, "m.playing(new)"),
    ("the outer ear's notch does not climb", "head.blood", "(60.0, 10600.0), (90.0, 11500.0)], up)", "(60.0, 10600.0), (90.0, 11500.0)], 0.0)", NOTCH, "hz > last + 300.0"),
    ("the ears are the wrong way round", "space.blood", "let (al, dl) = ear(-x, radius)\n    let (ar, dr) = ear(x, radius)", "let (al, dl) = ear(x, radius)\n    let (ar, dr) = ear(-x, radius)", EARS, "normal > 29.0"),
    ("nothing shades what is behind", "head.blood", "- 8.5 * behind", "- 0.0 * behind", BEHIND, "shade > 6.0"),
    ("the ear's filters jump at the edge of a block", "head.blood", "    if fresh {\n        s.now = to\n", "    if true {\n        s.now = to\n", CIRCLE, "analyse(c).problems() == \"\""),
    ("loudness is not weighted by pitch", "analyse.blood", "        sum += w * w\n", "        sum += x * x\n", LUFS, "(q.lufs + 3.01).abs() < 0.05"),
    ("clicks are not looked for", "analyse.blood", "        if d > 6.0 * std.f32.max(a, b) {", "        if d > 600.0 {", FAULTS, "q.clicks.len() >= 1"),
    ("a wave cut flat is not called clipped", "analyse.blood", "        if run == 2 { q.clipped.push", "        if run == 200000 { q.clipped.push", FAULTS, "clipped.len() > 100"),
    ("silence is not named", "analyse.blood", "    if q.peak_db < -60.0 {", "    if q.peak_db < -600.0 {", FAULTS, "starts_with(\"SILENT\")"),
    ("onsets are told late", "analyse.blood", "out.push((f * hop).to_f32() / rate)", "out.push((f * hop + 2048).to_f32() / rate)", ONSETS, "o.len() == 3"),
    ("samples of 24 bits lose their lowest byte", "wav.blood", "(le16(d, at) << 8) | (d[at + 2].to_u32() << 24)", "((le16(d, at) & 0xff00) << 8) | (d[at + 2].to_u32() << 24)", WAV, "abs() <= f.1"),
    ("a loop is written a sample short", "wav.blood", "c.loop_end.to_u32() - 1, 0, 0]", "c.loop_end.to_u32() - 2, 0, 0]", WAV, "b.loop_end == 900"),
    ("an unknown kind of WAV is read all the same", "wav.blood", "        if !known {", "        if !known && w.ch == 0 {", BROKEN, "is .Err(_)"),
    ("the picture has the low notes at the top", "picture.blood", "cv.dot(wx + x, sy + y, r, g, b)", "cv.dot(wx + x, sy + sh - 1 - y, r, g, b)", RISES, "row_of(s, 60) > row_of(s, 160) + 30"),
]

ORDER = "what goes into the ring comes out once and in order, round its end and round again"
FULL = "a full ring takes what it has room for, and loses nothing it has"
DRY = "what is not there in time is silence and is counted, and what follows is not lost"
PAST = "the callback never writes past the buffer it was given, whatever it is asked for"
THREADS = "two threads at once: every frame arrives, whole and in its place"
KEPT = "what a test plays into keeps the mixer's own samples, to the bit"
SCENE = "the scene: a shut wall takes at least 8 dB from every step behind it, and nothing in it is a fault"
SAYS = "listen says what it used, what it found and that nobody listened, and refuses what is no sound"
CLICK = "before the first click the time passes and nothing is handed over, and after it the sound is where it would have been"
AHEAD = "what is kept ready grows after a stretch that was missed, never over the most, and comes down again when it is quiet"
AWAY = "a frame that was away for long mixes no more than a tenth of a second for nobody, and hands over no more than is kept ready"
WANTS = "the device wants no more than what makes up the frames kept ready"

# The way to the device, in pkg/host. None of these opens it.
DEVICE = [
    ("on a page what is mixed before the click is handed over", "sound_page.blood", "            if !o.hears { return }\n", "", CLICK, "were handed over before the click"),
    ("on a page the time stands still before the click", "sound_page.blood", "p.owed += passed * MS.to_f64()", "p.owed += 0.0 * passed", CLICK, "frames passed in the mixer"),
    ("on a page the delay only ever grows", "sound_page.blood", "p.ahead = std.num.max(p.ahead - LESS, PAGE_AHEAD)", "p.ahead = std.num.max(p.ahead, PAGE_AHEAD)", AHEAD, "after twenty quiet seconds"),
    ("on a page one miss told twice counts twice", "sound_page.blood", "if s.now - p.grew >= ONE_MISS {", "if true {", AHEAD, "after one miss"),
    ("on a page a long stop is caught up with", "sound_page.blood", "0.0, LONGEST)", "0.0, 90000.0)", AWAY, "== 4736"),
    ("what goes round the ring's end is lost", "sound_ring.blood", "        if n > first { let _ = RingMemory.put(", "        if n > ROOM { let _ = RingMemory.put(", ORDER, "h.sample(i * 2) == (got + i).to_f32()"),
    ("a full ring is written over", "sound_ring.blood", "std.num.min(samples.len() / 2, ROOM - r.waiting())", "std.num.min(samples.len() / 2, ROOM)", FULL, "== 100"),
    ("what is missing is what lay in the buffer before", "sound_ring.blood", "        let _ = RingMemory.wipe(to + n * FRAME, 0, (frames - n) * FRAME)\n", "", DRY, "h.sample(i) == 0.0"),
    ("a gap is not counted", "sound_ring.blood", "    if n < frames { r.set(MISSED", "    if n > frames { r.set(MISSED", DRY, "== 312"),
    ("a gap throws away what comes after it", "sound_ring.blood", "    r.set(TAKEN, at + n)\n", "    r.set(TAKEN, at + frames)\n", DRY, "integer_overflow in host:host.Ring.waiting"),
    ("the callback believes the number and not the buffer", "sound_mac.blood", "std.num.min(frames.to_u64(), out.bytes.to_u64() / FRAME)", "frames.to_u64()", PAST, "h.sample(i) == 9.0"),
    ("the callback asks for memory", "sound_mac.blood", "    // Never more than the buffer holds, whatever is asked.\n", "    let more: Vec<u64> = Vec.filled(frames.to_u64(), 0u64)\n    if more.len() == 1 { return 1 }\n", FULL, BUDGET),
    ("the system's list of buffers is read four bytes early, as it was at first", "sound_mac.blood", "count: u32, gap: u32, channels: u32, bytes: u32, at: u64", "count: u32, channels: u32, bytes: u32, at: u64", FULL, "h.sample(1022) == 511.0"),
    ("the taker reckons its place from the filler's counter, which moves meanwhile", "sound_ring.blood", "    let at = r.count(TAKEN, RELAXED)\n", "    let at = r.count(WRITTEN, ACQUIRE) - r.waiting()\n", THREADS, "wrong.load(.Relaxed) == 0"),
    ("the feeder hands over a part twice", "sound.blood", "            Speakers.play(part)\n", "            Speakers.play(part)\n            if given == 0 { Speakers.play(part) }\n", KEPT, "Speakers.state().played == 5120"),
    ("the feeder asks for memory", "sound.blood", "            let part: [f32; 256] = [0.0; 256]\n", "            let part: Vec<f32> = Vec.filled(256, 0.0f32)\n", KEPT, BUDGET),
    ("the scene's wall never slides shut: it is open from the first step", "../sound_tool/src/sound_scene.blood", ".clamp(0.0, 4.0) }", ".clamp(3.9, 4.0) }", SCENE, "open - shut > 8.0"),
    ("the receipt keeps quiet about nobody having listened", "../sound_tool/src/sound_tool.blood", "nobody listened: the faults", "the faults", SAYS, "said.contains(\"nobody listened\")"),
    ("the device wants its full measure however much waits", "sound_mac.blood", "o.ahead - std.num.min(o.ring.waiting(), o.ahead)", "o.ahead", WANTS, "o.wants() == 300"),
]

class Counted:
    """Standard output, but for the line in which one table counts itself: the two are counted together at the end."""

    def __init__(self, out):
        self.out, self.rest, self.sums = out, "", [0, 0, 0]

    def write(self, text):
        lines = (self.rest + text).split("\n")
        self.rest = lines.pop()
        for line in lines:
            n = re.fullmatch(r"planted=(\d+) caught=(\d+) survived=(\d+)", line)
            if n:
                self.sums = [a + int(b) for a, b in zip(self.sums, n.groups())]
            else:
                self.out.write(line + "\n")

    def flush(self):
        self.out.flush()


if __name__ == "__main__":
    counted = Counted(sys.stdout)
    with contextlib.redirect_stdout(counted):
        for package, plants in (("pkg/sound", PLANTS), ("pkg/host", DEVICE)):
            try:
                planting.main(package, package + "/src/", plants)
            except SystemExit:
                pass
    planted, caught, survived = counted.sums
    print(f"planted={planted} caught={caught} survived={survived}")
    sys.exit(1 if survived or planted == 0 else 0)
