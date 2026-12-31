#!/usr/bin/env python3
"""Plant one fault at a time in pkg/gfx and show that the named check catches it (AGENTS.md rule 3).

Run from the root of a scratch copy:  python3 pkg/gfx/tools/plant.py [WORD [PART/PARTS]]
With WORD, a regular expression, only the plants whose name it is found in are run ("" is all of them); with 1/3, the first of three equal parts,
so that several copies can share the work. It edits the tree it stands in: never run it where somebody works. Each plant edits one file under pkg/gfx/src, runs
`blood test pkg/gfx` (or, for a fault the built program must report, builds gfx.look.main and runs it; or runs
frame.sh, for a fault its own checks must report), and puts the file back. A plant counts as caught only when the test it names is among the failures AND the words
given for it are in that test's own failure text or in the source line of the assert that fired: a test that goes
red for another reason does not count.
The script exits 1 if any fault survives, and leaves the tree as it found it either way.

Most of the catching tests draw on the chip, off screen. No window is opened and nothing makes a sound.
"""
import os, re, shutil, subprocess, sys

SRC = "pkg/gfx/src/"
ENV = dict(os.environ, BLOOD_NO_VERDICT_CACHE="1")

T_BIT = "what stands is the picture to the bit that it was when every frame told it anew: at rest, when it begins to move, changes colour, goes and comes to rest elsewhere"
T_SIDES = "a ball is told to be outside a view, inside or neither as its own points are"
B_SAME = "a machine of many parts is the same picture to the bit in one call as in one for each: lamps with maps, fog, glass, holes, a surface of the game's own, parts that move, hide and are coarser far off"
B_LAND = "a land of tiles is the same picture to the bit in a few calls as in one for each tile, with nobody naming it, and a tile that stands twice against what was said is there twice"
B_MIRROR = "a machine drawn together is the same under a far light and in a flat mirror"
B_FORMS = "every vertex stage of a mesh has its second form for a bunch, which leaves out where nobody sits, also in the wind and painted"
C_BYTES = "a mesh gets the same coarser ones to the bit on every machine"
C_BITS = "coarser meshes made a little at a time are those that are made at once, whatever the piece"
C_CLOSED = "what is small already gets none, what hangs on joints keeps them, and a round thing keeps no hole where its last row meets its first"
C_HONEST = "a coarser mesh is no further off than it says, and an open border stays where it is"
C_WHICH = "which one is drawn goes by how far off it would be in the picture, by what shines, and by what the thing allows; a map goes by its own dots"
C_CASTS = "the shadow of who hangs on joints is as fine as one sees it: whole near by, coarser far off, and finer again when one comes up to somebody who stands still"
H_ROOM = "a frame of more joints than there was room for gets it, in one view and in two, and is the picture of one that had it"
C_KNEE = "what hangs on joints is no further off than its coarser mesh says when it is bent, too: a knee keeps its corners"
H_DYES = "two who wear the same in other colours share one mesh, and each is in their own"
H_SAME = "figures that share a mesh and hang on their joints are the picture, the shadow and the motion of figures that are each bent alone"
H_VIEWS = "somebody who hangs on joints is in every view as in a picture of that view alone, with the far light's shadow of it"
T_VIEWS = "what stands is told once for all views, each sees it to the bit as if it were told anew, a screen among it is drawn, and one that a view must not have is not in that one"
C_VIEWS = "each view has its own meshes by its own dots: a small one coarser than a large one, and one that is near finer than one that is far"
C_WALK = "on a walk past a crowd nobody sees that far ones are coarser: no picture is another, also not where one mesh gives way to the next"
F_STEPS = "each step of quality has no more than the one over it, the highest is what was asked for, and none is enlarged too far"
F_FEWER = "with half the looks a wide lamp's shadow and a mirror are nearly what they are with all, and the other half is really left out"
F_COSTED = "each cost is the frame without one part of its own, and only the first is the whole frame"
F_COSTS = "a frame's costs name every part once, the whole first, and a layer that times nothing says so"
SCENE = "the test scene is a picture: it passes the check and every instance is seen and lit"
SAME = "the same scene gives the same bytes, picture after picture and device after device"
IDS = "under the dot where a thing's middle lands is that thing's id, and no dot holds any other number"
NEAR_SIDE = "what is seen of a ball is its near side, at its distance in metres"
NEARER = "of two things one behind the other the nearer is seen, whichever is given first"
ROUND = "a ball is as wide as it is tall, whatever the picture's shape and however its rows are padded"
GREY = "a known grey under a known light has the byte the tone map and the sRGB curve give"
SUN = "the side that faces the sun is bright, the side that faces away is not, and the ball darkens the ground behind it"
SQUARES = "the ground is drawn in squares of one metre that stay put when the camera moves"
CAPSULE = "a capsule stands as tall as its straight part and its two caps, and turns with its instance"
EDGE = "the edge of the field of view is the edge of the picture, whatever its shape"
THROUGH = "the way through a dot leads to places that land on that dot, as far ahead as was gone"
CHECK = "a black picture and a flat one fail the check, a varied one passes"
CRC = "every chunk of a PNG carries the checksum of its kind and data"
HASH = "a picture's hash is the same for the same dots and changes with any one of them"
WINDING = "every triangle of every mesh turns counter-clockwise seen from outside"
PACKED = "a packed frame has the shader's sizes, its instances by mesh, and each id in its place"
BUDGET = "a scene over the budget, and a picture of no dots, are refused with the number"
SUN_VIEW = "the sun's picture holds everything that throws a shadow, and nothing is drawn of it when nothing does"


# The deferred path. Every plant of it begins with "frame:", so `plant.py frame:` runs them alone.
F_MESH = "meshes made by rule are seen from outside, with normals that point out"
F_ASKS = "of the cones that ask for a map the first by priority and then by size have one, and never more than there are"
F_FADE = "a shadow goes over ten frames and the next one comes over ten, and two of one size do not take turns"
F_REDRAW = "a shadow map is drawn again when something in its cone moved, and not when something outside it did"
F_SEEN = "what is outside the picture is left out, things of one mesh lie together, and each is there once"
F_AGAIN = "what comes after a cut is the same whatever came before it"
V_MIRRORS = "each view looks into its own mirrors, and one that names none into the frame's"
V_SCREEN = "a view on a screen in the world is what the screen shows, drawn only while somebody sees the screen"
V_DEEP = "a screen that is seen on itself stops as deep as it says, and is dark there"
V_HIDDEN = "a thing can be hidden from one view and still be there for the others, with its shadow"
V_CAMERA = "each view has its own camera, a later one lies over an earlier one, and between them there is nothing"
V_TIME = "the time of a frame of several views begins with that frame"
V_READ = "a view's own pictures are read by its key, each as large as that view"
V_ROUND = "a lamp to all sides has its shadows in two views at once, and its maps are drawn once for both"
V_LESS = "a view that asks for less has less, and what another asks for is there for it"
V_TURNS = "of what stands in the world only so many are drawn in one frame, in turn: one that rests keeps its picture, a cut and one that comes into sight wait for nobody"
V_LITTLE = "a view may be coarser than the frame, and leave out what is small in it: for that view alone"
V_SHUT = "a sky lights what is dull by all of it, is mirrored by what is smooth, is seen behind, turns, dims, and is shut out by a box"
V_ONE = "one view of the whole picture is the picture of a frame that names none, to the byte"
F_CUT = "a cut forgets the frame before: nothing has moved, and the camera has not either"
F_MEMORY = "packing a frame asks for no memory once the lists have grown"
F_ASKED = "a warm frame asks for memory only as often as bgpu does by itself"
F_BUDGET = "a frame over the budget, and one that names what is not there, are refused with the number"
F_JITTER = "the jitter meets every part of a dot, and what is seen in a dot is what lies there"
F_MOTION = "a dot's motion is where its place was on the picture before, for a camera that moves and a thing that moves and turns"
F_LIGHT = "every dot has the light that all lamps in reach give it, added one after another on the processor"
F_GLOW = "what glows is as bright as its material says, and the screen shows it by the tone map's curve and the exposure"
F_PIPES = "what was made ready is all there is, whatever of it a frame has in it"
N_TABLE = "the table of what each part of the picture moves and holds is what it was"
N_FREE = "an extra that is not asked for adds nothing to a frame, and one that is adds only what it is made of"
N_CHIP = "the chip holds the pictures that the table counts and no other, each alone and all together, and gives them back"
N_MADE = "no shader is there before something needs it, and each is made once"
N_OWN = "a frame with a light of the game's own, or none, draws whatever is in the place, in one step, in two, finer, and over the kept pictures"
N_DIMS = "one thing's tint and how much of its glow it has are seen by whatever light: in one step, and over the kept pictures"
N_READS = "whoever will ask how far off things are changes no dot of what is shown"
S_STAYS = "a slow chip is brought under the time in half a second and stays there for ten minutes with hardly a step"
S_TURNS = "a place that is heavy and light by turns has no dots that go up and down with it"
S_BACK = "when the chip gets slower the dots go down at once, and when it is quick again they come back a step at a time"
S_WINDOW = "the dots of a window's frames follow the time that is told, with the light of the frame before kept; a picture that is drawn to be looked at has all of them"
S_CLOCK = "a window's frames are timed by the chip's own clock, and not one is waited for"
F_TIMES = "a timed frame says what each part that ran took, and says of a part that did not run that it did not"
F_DISCARD = "no shader throws a dot away: it would cost the chip its early depth test"
F_BEHIND = "what stands in a cone is dark behind it and nowhere else, and its shadow goes with it"
F_GRAZED = "a surface that a lamp only grazes throws no shadow on itself"
W_FRAME = "the deferred frame has the words over it as the painter without a chip lays them, for one picture, and also from a canvas that another chip drew"
W_SHORT = "a frame that is one pass, with no light of ours, has the same words over it, with one dot to a dot and with four"
W_SMALL = "the small renderer has the same words over its picture, and its depth and its ids know nothing of them"
W_WINDOW = "a window is given the words too, byte for byte as a picture off screen is, by both paths"
W_REFUSED = "words laid out for another size, and more of them than there is room for, are refused with the numbers"
W_WARM = "words that were on the frame before ask for no memory of ours"
F_TEN = "a shadow comes over ten frames"
F_REACH = "with no map a cone's light ends at the first wall along its axis"
F_FOG = "fog takes of the light what its density and the way's length say, and gives what it throws on"
F_AIR = "a cone lights the air, a ball in it keeps the air behind it dark, and so does a reach when there is no map"
F_STAYS = "fog stays where it is in the world while the camera goes by"
F_MIRROR = "a smooth floor mirrors what stands on it, where the camera was or is, and a rough one does not"
F_GLASS = "glass tints what is behind it and nothing before it, and particles are hidden behind it and seen before it"
F_WEIGHT = "a pool brought down by its weight goes with no jump, and at none it is gone"
F_DROP = "a drop stays where it is in the world when the camera moves, and moves by as much as its pool did"
F_LEANS = "rain leans towards a camera that runs, and falls straight for one that stands or has just cut"
F_SCALE = "moving and still, an upscale over time is nearer to a picture of four times the dots than a plain filter is"
F_GONE = "our own upscale keeps nothing of what is gone, and nothing from before a cut"
F_SHOWN_AT = "for a window as many dots are reckoned as there is time for, in the window's shape, and it is never enlarged more than MetalFX can"
Y_PARTS = "a mesh of the yard is empty until its last part is laid, is then what it was filled with, and can be filled again"
Y_FENCE = "what is no mesh of the yard, lies beyond its fence or is longer than it says is refused"
D_FULL = "the full picture in a little one's stead is the full picture to the bit, of either size, laid in parts; and from where its dots are smaller than the picture's the little one looks the same"
Y_CUT = "the two parts of a mesh are cut where its points end, wherever the bytes are cut"
F_FOLLOWS = "the pictures follow the window's size, and a window with no dots is shown nothing"
F_WINDOW = "a window is given, byte for byte, the picture that is drawn off screen, at each size it takes, and nothing of the size before"
F_ROUND = "what shines has a glare round it that is less further off and alike on every side, and what a picture can show has none"
F_STILL = "the glare of a small light holds still while the light goes over the picture, and one very bright dot does not fill it"
F_GRADE = "contrast, colour, the two tints and the corners' dark are what they are by hand, in the middle and at a corner"
F_GRAIN = "grain wavers from dot to dot and from frame to frame about the picture without it, and is the same after a cut"
F_NO_GLARE = "with no glare asked for, or with it left out, its passes do not run and the picture is the one without it"
F_ITSELF = "a surface is no shade on itself: with contact asked for a bare floor has the light it had, to the last bit"
F_FOOT = "what touches the ground darkens it there and no further than the march goes, in the frame in which it is there"
F_WIDE = "a lamp that is wide has a shadow that is sharp beside what throws it and soft far from it, and a point's is sharp all along"
F_CORNER = "light from all around reaches a corner less than open ground, and never none of it"
F_NONE = "with the shade left out a frame is the frame of one that asks for none, and its passes do not run"
F_BLUR = "what a floor mirrors is as blurred as the floor is rough"
F_SETTLED = "what a worn floor mirrors holds still while nothing moves, and with the second pass left out it does not"
F_AWAY = "a mirror keeps nothing of what has gone"
F_GLOW_PICTURE = "what has a picture of its glow shines where the picture is bright, in its colour, and is lit as anything else where it is black"
F_WATER = "water a quarter the size looks from a quarter of the way as the full size does from all of it"
F_THIN = "a thin sheet gives on what light falls on its other side, by hand, with the shadow of what stands there, and a thick one gives nothing"
F_BORN = "what is born in a place goes where its speed and its fall take it, and nowhere else"
F_EVEN = "what sways lies as evenly in its box as what does not"
F_ROOF = "no drop and no flake is seen under a roof, but beside it, above it, and where the wind blows in"
F_RING = "a ring on the ground asks for a roof over the ground, not over where its drop was"
F_BLINKS = "of what blinks about a quarter shines at any time, never all at once and never none"
F_JUMP = "flames, sparks and smoke have no jump from frame to frame, and are the same again at the same time"
F_LAYOUT = "every number of a frame lies where the shader's own structs say it does, and each struct is as long as it is packed"

# (what the fault is, file, text to find, text to put, "test", "run" or "frame.sh", what must catch it, words its failure must hold)
L_LENS = "a small light out of focus is as wide as its lens says, in focus it is itself, and a wider opening makes it wider"
L_STREAK = "what moves is drawn out by as far as it goes while the shutter is open, the camera's part and the things' each by their own number"
L_SKY = "a sky lights what is dull by all of it, is mirrored by what is smooth, is seen behind, turns, dims, and is shut out by a box"
L_ROUND = "what a dull surface has of a sky is what all of it comes to, and each softer copy of an even sky is that sky"
L_HDR = "a sky's file is read as it was written, packed or not, and one that is broken is refused in words that say where"
L_BEHIND = "a thing is where its image stands behind the mirror, a place on the mirror is where it is, the other way round, and what is before the mirror is cut off"
L_GLASS = "a mirror shows a light that stands behind the camera, in its place, the more blurred the rougher it is, and no other surface shows it"
F_BALL = "a lamp's ball holds all that its light falls on, also of a wide cone with no map, whose light ends at a wall across its way"
F_DARK = "a lamp that is dark costs nothing: it is in no list, its map is not drawn, and a lamp that shines has that map before it"
L_GLOWS = "what has a picture of its glow keeps that picture under a surface function, and what has none has all of its glow"
L_OWN = "a shader with a fault is refused with its own line and what is wrong there, and what names it is drawn as if it did not"
L_LAST = "the last look is given the dot's colour, its place, how far it is and which way it faces, and has the last word but for the words"
L_PLAIN = "a frame that asks for none of what came later is drawn in the plain form, whose text has none of it, and each of those things asks for the wide one"
L_BOXES = "the boxes of a far light hold all that the camera sees up to its reach, have one size whichever way one looks, and go on by whole dots"
L_STAR = "a far light lights what faces it by its colour, what stands in its way throws a shadow, wider the further off it stands and the wider the light, and a map is drawn again only when something moved"
L_STAR_MORE = "a far light stands in the fog with its shadow, comes through what is thin, is in a mirror, and is seen in the sky where it stands"
L_THIN = "light comes through what is thin and not through what is thick, in the colour of what is inside"
L_FLESH = "light goes further round what it enters, red further than blue, no brighter where it falls straight, and what does not say so has none of it"
L_PICTURE = "a particle of a picture shows it upright and as large as it says, only where the picture is, turns when told, and goes through a film in its life"

R_SIDES = "a lamp to all sides that asks for shadows has them on every side, above and below, with no seam where its maps meet"
R_OWN = "a light of the game's own has a lantern's shadows by the same word as ours, a cartoon's and one of one bit, in one step and with air in it"
N_AGAIN = "shadow maps that were given back are drawn whole when a lamp asks again, and after pictures of another size they are what they were"
R_WIDE = "a wide lamp to all sides has shadows that are sharp beside what throws them and soft further off, across the edges of its maps too, and no light where all of it is hidden"
R_POST = "the shadow of a thin post near a wide lamp is as soft on a far wall as the lamp seen past the post is"
R_RESTS = "each of the six maps of a lamp to all sides rests by itself: only the one in which something moved is drawn again"
R_UNSEEN = "a side of a lamp whose light falls on nothing that is seen is not drawn, and is the moment it is looked at"
R_POOL = "one pool of maps serves cones and lamps to all sides alike: six or none for the one, what is left for the other, and who has none is named"
R_COMES = "a lamp to all sides that comes into the picture has its shadow at once, and one that was out of it keeps its maps while nobody wants them"
R_HAZE = "haze about a lamp to all sides is dark behind what stands in its light"
R_AMONG = "of lamps to all sides that one stands among, those ahead have the maps, and of those with none the largest are named first"

PLANTS = [
    ('xray: under a sky that lives there is no light of it', 'xray_draw.blood',
        'if live { kit.look_live ?? kit.look } else { kit.look }',
        'kit.look', "test", "xray: under a sky that lives clay and light alone have that sky's light, as the picture has it", 'under a sky of'),
    ('xray: birds are seen through walls', 'xray_motes.blood',
        '"fs_edged", laid, before,',
        '"fs_edged", laid, nobody_nearer(),', "test", 'xray: a bird and a flake are in the edges and in the count of layers where they are seen, and hidden behind what stands before them', 'behind the box'),
    ('xray: a thing has the state of the one before it', 'xray.blood',
        'if all[m].to <= number { low = m + 1 }',
        'if all[m].to < number { low = m + 1 }', "test", 'xray: a thing has the colour of what is said of its number, drawn or as a ghost, and what nobody speaks of is grey', 'state_in'),
    ('xray: the second eye decides what is drawn', 'frame_pack.blood',
        '    k.pack_seen(f, spans, lens)\n    k.pack_lamps(',
        '    k.pack_seen(f, spans, match f.second_eye() { .Some(e) => e.camera.lens(k.shape ?? k.sizes.inner), .None => lens })\n    k.pack_lamps(', "test", 'xray: with a second eye the lists are those of the first to the last number, whatever the second looks at', 'one.runs == two.runs'),
    ("xray: a frame that asks for none keeps the last one's", 'xray_draw.blood',
        '        s.let_xray_go(mut t)\n        g.sheets = .Some(move t)\n        return',
        '        g.sheets = .Some(move t)\n        return', "test", 'xray: a frame with an xray before it, or with one that only counts, is to the bit what it was', '== was'),
    ('xray: a corner does not know which of the three it is', 'xray_shaders.blood',
        '    let k = corner % 3u;',
        '    let k = corner % 2u;', "test", 'xray: the edges of the wire lie on the edges of the triangles, and between them the picture is what it was', 'wire'),
    ('xray: everything is told to be the finest', 'xray.blood',
        'let (root, made) = (l.root(run.solid), coarser_by(k.spans, run.solid))',
        'let (root, made) = (l.root(run.solid), 0u32)', "test", "xray: counts are those of the frame's own lists, and by fineness they add up to all", 'kinds >= 3'),
    ('xray: what is drawn has a ghost as well', 'xray.blood',
        'if !is_seen[slot.to_u64()] && far <= 0.0',
        'if far <= 0.0', "test", 'xray: with a second eye the lists are those of the first to the last number, whatever the second looks at', 'told.counts.copies + ghosts == 400'),
    ('xray: a screen in the world shows how it is made', 'views.blood',
        'else if v.to is .None { of.xray } else { .None }',
        'else { of.xray }', "test", 'xray: several views, one of them on a screen in the world: each on the picture has its own, and the screen shows what it always does', '== was'),
    ('xray: the sky is there below the horizon too', 'xray_draw.blood',
        'if y.looks_on { pass',
        'if false { pass', "test", 'xray: where the first eye has nothing drawn the second one sees no sky below the horizon, and above it sees it as ever', 'down[0] < 60'),
    ("bunch: every part is drawn by the corners of its finest mesh", "bunch.blood", "    while at != its && spans[at.to_u64()].coarser > 0 {", "    while false && at != its && spans[at.to_u64()].coarser > 0 {", "test", B_SAME, "when the parts are drawn together"),
    ("bunch: a coarser part has the points of another", "bunch.blood", "x.seat.to_u64() + 1) * 4, spans[x.solid.to_u64()].first_point)", "x.seat.to_u64() + 1) * 4, spans[s.sits[t.from].solid.to_u64()].first_point)", "test", B_SAME, "when the parts are drawn together"),
    ("bunch: it is drawn after all meshes and not where its first would be", "bunch.blood", "s.tables.push(Table { key: first.list * many + least", "s.tables.push(Table { key: first.list * many + many - 1", "test", B_SAME, "when the parts are drawn together"),
    ("bunch: a part that the game's own surface draws has no pipeline", "bunch.blood", "    own\n}\n\n/// One part that a view sees", "    own & 0\n}\n\n/// One part that a view sees", "test", B_SAME, "when the parts are drawn together"),
    ("bunch: a tile that stands twice is there once", "bunch.blood", "s.sits[i].which = a.which + 1; twice = true", "twice = true", "test", B_LAND, "when the parts are drawn together"),
    ("bunch: a surface that only tiles have has no pipeline for them", "bunch.blood", "if !f.tiled.is_empty() { for m in f.tiled {", "if false { for m in f.tiled {", "test", B_LAND, "when the parts are drawn together"),
    ("bunch: every tile sits in the first seat", "seen.blood", "which: STANDS_ALONE, seat: own.1", "which: STANDS_ALONE, seat: 0", "test", B_LAND, "when the parts are drawn together"),
    ("bunch: nothing of one is drawn into a mirror", "planar.blood", ".Some(draws.reflect), draws.together)", ".Some(draws.reflect), .None)", "test", B_MIRROR, "when the parts are drawn together"),
    ("bunch: where nobody sits is drawn all the same", "bunch.blood", "if (lists[slot] == 0xffffffffu) { NOBODY }", "if (false) { NOBODY }", "test", B_FORMS, "0xffffffffu"),
    ("a drum's lower end is seen from inside", "mesh.blood", "else { [a, a + 1, first + across] }", "else { [a, first + across, a + 1] }", "test", WINDING, "assert turn.dot(na.add(nb).add(nc)) > 0.0"),
    ("words: they are drawn before the picture and not after it", "frames_bgpu.blood",
     "    show.draw(0..3)\n    if t.xray_lay() is .Some(l) { l.draw(mut show, t.works.globals_group, to.window) }\n    t.works.brush.draw(mut show, to.words, words)\n", "    t.works.brush.draw(mut show, to.words, words)\n    if plain is .Some(q) { show.set_pipeline(q) }\n    show.set_bind_group(0, t.works.globals_group)\n    show.set_bind_group(1, from)\n    show.draw(0..3)\n    if t.xray_lay() is .Some(l) { l.draw(mut show, t.works.globals_group, to.window) }\n",
     "test", W_FRAME, "the furthest byte is"),
    ("words: a second chip is sent only the letters that are new to the canvas", "words.blood",
     "if w.has_letters { c.atlas.changed() } else { Option.Some((0u32, text.ATLAS)) }", "c.atlas.changed()",
     "test", W_FRAME, "the furthest byte is"),
    ("words: letters that come later are not sent", "words.blood",
     "if w.has_letters { c.atlas.changed() } else", "if w.has_letters { Option<(u32, u32)>.None } else",
     "test", W_FRAME, "new letters: the furthest byte is"),
    ("words: they stay for the pictures after", "words.blood",
     "    let n = w.items\n    w.items = 0\n", "    let n = w.items\n",
     "test", W_FRAME, "assert Frames.draw(f)?.words == 0"),
    ("words: they are blended as if their colours were not yet weighed", "words.blood",
     "module: module, entry_point: \"fs_words\", targets: [.Some(.{ format: format, blend: .Some(bgpu_types.BlendState.PREMULTIPLIED_ALPHA_BLENDING)",
     "module: module, entry_point: \"fs_words\", targets: [.Some(.{ format: format, blend: .Some(bgpu_types.BlendState.ALPHA_BLENDING)",
     "test", W_SMALL, "the furthest byte is"),
    ("words: over a frame that is one pass they are blended so", "words.blood",
     "BlendState.PREMULTIPLIED_ALPHA_BLENDING) })] }),\n        depth_stencil", "BlendState.ALPHA_BLENDING) })] }),\n        depth_stencil",
     "test", W_SHORT, "the furthest byte is"),
    ("words: the small renderer forgets them in a window", "bgpu.blood",
     "by: .Some(tonemap), words: over }, words)", "by: .Some(tonemap), words: over }, Inked {})",
     "test", W_WINDOW, "assert bytes_apart(bytes, render(test_scene(0.6), sizes.output)?.colour) == 0"),
    ("words: those of another size are stretched over the picture", "words.blood",
     "if n > 0 && w.size != size {", "if false {",
     "test", W_REFUSED, "assert odd is .Err(e)"),
    ("words: all are laid out anew each time", "words.blood",
     "    if w.items == 0 { return }\n", "    if w.items == 0 { return }\n    for _ in 0u32..99 { let made: Vec<u8> = Vec.filled(8, 0u8); let _ = made.len() }\n",
     "test", W_WARM, "heap_budget_exceeded"),
    ("the light left out of the shader", "shaders.blood",
     "let light = globals.ambient.rgb + globals.sun_colour.rgb * (facing * sunlit(in.world, n));", "let light = vec3<f32>(facing * sunlit(in.world, n)) * 0.0;",
     "test", SCENE, "assert check(p.colour) == .Ok"),
    ("every light put out, in the built program: the picture is black", "../program/src/look.blood",
     "if a.no_light { scene = scene.without_light() }", "if true { scene = scene.without_light() }",
     "run", "check=FAIL-black", "exit 3"),
    ("the built program calls a black picture a success", "../program/src/look.blood",
     "    if looked.verdict() is .Ok { 0 } else { 3 }", "    0",
     "run-fault", "exit 3", ""),
    ("the depth test off", "bgpu.blood",
     "let nearer = bgpu_types.DepthStencilState { format: DEPTH, depth_write_enabled: .Some(true), depth_compare: .Some(.Less) }",
     "let nearer = bgpu_types.DepthStencilState { format: DEPTH, depth_write_enabled: .Some(true), depth_compare: .Some(.Always) }",
     "test", NEARER, "assert nearer_is_seen(a) && nearer_is_seen(b)"),
    ("culling reversed: the far side of everything is drawn", "bgpu.blood",
     "let solid = bgpu_types.PrimitiveState { cull_mode: .Some(.Back) }", "let solid = bgpu_types.PrimitiveState { cull_mode: .Some(.Front) }",
     "test", NEAR_SIDE, "assert d > 8.99 && d < 9.02"),
    ("ids off by one", "pack.blood",
     "for x in [it.id, 0u32, 0, 0] { instances.push_u32_le(x) }", "for x in [it.id + 1, 0u32, 0, 0] { instances.push_u32_le(x) }",
     "test", IDS, "assert p.id_at(x, y) == .Some(it.id)"),
    ("the id picture is cleared to 0, which is somebody's id", "bgpu.blood",
     "let nothing = bgpu_types.Color { r: NOTHING.to_f64(), g: 0.0, b: 0.0, a: 0.0 }", "let nothing = bgpu_types.Color { r: 0.0, g: 0.0, b: 0.0, a: 0.0 }",
     "test", IDS, "assert p.id_at(320, 5) is .None"),
    ("ids blended: each dot holds the mean of its id and the id beside it", "gpu.blood",
     "        ids.push(word(drawn.ids, at))\n",
     "        ids.push(((word(drawn.ids, at).to_u64() + word(drawn.ids, if i + 1 < dots { at + 4 } else { at }).to_u64()) / 2).to_u32())\n",
     "test", IDS, "for id in p.ids { assert id == NOTHING || (id >= TEST_GROUND && id <= TEST_SLAB) }"),
    ("a PNG with a wrong checksum", "png.blood",
     "out.push_u32_be(std.hash.crc32(body.view_of()))", "out.push_u32_be(std.hash.crc32(data))",
     "test", CRC, "assert std.hash.crc32(file[start - 4..start + length]) == sum"),
    ("the camera's aspect wrong: a wide picture is squeezed", "camera.blood",
     "let scale_x = scale_y * size.height.to_f32() / size.width.to_f32()", "let scale_x = scale_y",
     "test", EDGE, "assert near(side.x, size.width.to_f32(), 0.01)"),
    ("the camera's aspect wrong, as the chip draws it", "camera.blood",
     "let scale_x = scale_y * size.height.to_f32() / size.width.to_f32()", "let scale_x = scale_y",
     "test", ROUND, "assert wide >= least && wide <= most"),
    ("the check passes a flat picture", "check.blood",
     "    if l.spread < 4.0 || l.colours < 16 { return .Flat }\n", "",
     "test", CHECK, "assert check(flat) == .Flat"),
    ("the check passes a black picture", "check.blood",
     "    if l.brightest < 16 { return .Black }\n", "",
     "test", CHECK, "assert check(black) == .Black"),
    ("rows keep the bytes the chip pads them with", "bgpu.blood",
     "    if padded == row { return all }\n", "    if true { return all }\n",
     "test", ROUND, "bytes for a picture of 400x640"),
    ("the tone map left out", "shaders.blood",
     "return vec4<f32>(c / (1.0 + bright), 1.0);", "return vec4<f32>(c + vec3<f32>(bright * 0.0), 1.0);",
     "test", GREY, "assert r >= 155 && r <= 157 && r == g && g == b"),
    ("the picture is not sRGB", "bgpu.blood",
     "const SHOWN: bgpu_types.TextureFormat = .Rgba8UnormSrgb", "const SHOWN: bgpu_types.TextureFormat = .Rgba8Unorm",
     "test", GREY, "assert r >= 155 && r <= 157 && r == g && g == b"),
    ("nothing throws a shadow", "shaders.blood",
     "if (globals.sun_dir.w == 0.0) { return 1.0; }", "if (globals.sun_dir.w >= 0.0) { return 1.0; }",
     "test", SUN, "assert luma(p.colour_at(ox, oy)) > luma(p.colour_at(sx, sy)) + 40"),
    ("the ground's squares follow the camera", "shaders.blood",
     "in.world - it.origin.xyz);", "in.world - it.position.xyz);",
     "test", SQUARES, "assert tones[0] != tones[1] && tones[0] != tones[2] && tones[0] == tones[3]"),
    ("a capsule's halves are not pulled apart: it is a ball", "shaders.blood",
     "vec3<f32>(0.0, cap * it.dims.w, 0.0)", "vec3<f32>(0.0, cap * 0.0, 0.0)",
     "test", CAPSULE, "assert wide >= 33 && wide <= 37 && tall >= 102 && tall <= 107"),
    ("targets of another size are kept for the next picture", "bgpu.blood",
     "        if t.size == size { return t }\n", "        if true { return t }\n",
     "test", SAME, "overrunning the bounds of the Source texture"),
    ("the hash leaves out the id picture", "picture.blood",
     "    for id in p.ids { out.push_u32_le(id) }\n    out\n", "    out\n",
     "test", HASH, "assert p.bytes().len() == 2 * 2 * 4 * 3"),
    ("triangles turn the other way", "mesh.blood",
     "for k in [a, b, d, a, d, c] { corners.push(k.to_u16()) }", "for k in [a, d, b, a, c, d] { corners.push(k.to_u16()) }",
     "test", WINDING, "assert turn.dot(na.add(nb).add(nc)) > 0.0"),
    ("every mesh's run takes every instance, whatever its shape", "pack.blood",
     "            if drawn_with != mesh { continue }\n", "            if false { continue }\n",
     "test", PACKED, "assert p.instances.len() == scene.instances.len() * INSTANCE_BYTES"),
    ("an instance's id is packed one word from its place", "pack.blood",
     "for x in [it.id, 0u32, 0, 0] { instances.push_u32_le(x) }", "for x in [0u32, it.id, 0, 0] { instances.push_u32_le(x) }",
     "test", PACKED, "assert ids == [TEST_BOX, TEST_SLAB, TEST_BALL, TEST_CAPSULE, TEST_GROUND]"),
    ("a scene over the budget is drawn anyway", "pack.blood",
     "if scene.instances.len() > INSTANCE_BUDGET {", "if false {",
     "test", BUDGET, "assert many is .Err(e) && e.why.contains(\"4101\")"),
    ("the sun's picture begins behind the nearest thing", "pack.blood",
     "let (near, far) = (radius * 0.5, radius * 3.5)", "let (near, far) = (radius * 1.6, radius * 3.5)",
     "test", SUN_VIEW, "assert q[0] > -1.0 && q[0] < 1.0"),
    ("this machine has no adapter: every test on the chip fails and names what is missing", "bgpu.blood",
     "let instance = bgpu.Instance.new(bgpu_types.InstanceDescriptor { display })", "let instance = bgpu.Instance.new(bgpu_types.InstanceDescriptor { display, backends: bgpu_types.Backends.NOOP })",
     "test", SCENE, "no GPU adapter"),
    ("the way through a dot is as wide as it is tall, whatever the picture's shape", "camera.blood",
     "    let right = (x / size.width.to_f32() * 2.0 - 1.0) / l.scale_x", "    let right = (x / size.width.to_f32() * 2.0 - 1.0) / l.scale_y",
     "test", THROUGH, "assert near(spot.x, x, 0.02) && near(spot.y, y, 0.02)"),
    ("the way through a dot is a metre long, not a metre ahead", "camera.blood",
     "    l.ahead.add(l.side.scale(right)).add(l.up.scale(upward))", "    l.ahead.add(l.side.scale(right)).add(l.up.scale(upward)).unit()",
     "test", THROUGH, "assert near(spot.depth, d, d * 0.0001)"),
    ("views: a view with no mirrors of its own has those of the view before it", "views.blood",
     "    f.mirrors.clear()\n    if v.mirrors[0] is .None { for m in of.mirrors { f.mirrors.push(m) } }\n", "    if v.mirrors[0] is .Some(_) { f.mirrors.clear() }\n",
     "test", V_MIRRORS, "has it in its mirror"),
    ("views: a screen in the world stands on its head", "frame_shaders.blood",
     "select(1.0 - p.y, p.y, g.star_deep.w < -90000.0)", "1.0 - p.y",
     "test", V_SCREEN, "above the middle it is"),
    ("views: a screen that nobody sees is drawn", "views.blood",
     "            if !seen { continue }\n            if level >", "            if level >",
     "test", V_SCREEN, "views == 1"),
    ("views: a screen in itself goes on for ever as the first one", "views.blood",
     "if level > std.num.min(std.num.max(v.deep, 1), DEEPEST) {", "if level > DEEPEST {",
     "test", V_DEEP, ""),
    ("views: what is hidden from one view is hidden from none", "seen.blood",
     "(asked.casting && !t.casts) || t.hidden_in & asked.bit != 0 { continue }", "(asked.casting && !t.casts) { continue }",
     "test", V_HIDDEN, ""),
    ("views: what several views left is taken for this frame's own past", "views.blood",
     "    g.pack.number = 0\n    g.pack.star = [NO_BOX; 3]\n}", "}",
     "test", V_ONE, "== first"),
    ("views: whoever waited longest waits on", "views.blood",
     "if a.0 != b.0 { a.0.cmp(b.0) } else { a.1.cmp(b.1) } }\n            let had", "a.1.cmp(b.1) }\n            let had",
     "test", V_TURNS, "and is then"),
    ("views: one that comes into sight has to wait", "views.blood",
     "if b.drawn > 0 && b.seen == g.frames &&", "if b.drawn > 0 &&",
     "test", V_TURNS, ""),
    ("views: a view is as fine as the frame", "views.blood",
     "    f.coarse = of.coarse * v.coarse\n", "",
     "test", V_LITTLE, "things and triangles"),
    ("views: what stands is drawn however small it is", "seen.blood",
     "                if few && 2.0 * b.r", "                if false && 2.0 * b.r",
     "test", V_LITTLE, "standing true"),
    ("sky: under a thing that goes about it is as light as beside it", "sky.blood",
     "return let_in(p, 1.0); }", "return 1.0; }",
     "test", V_SHUT, "lets a quarter in"),
    ("views: a view looks where the first one does", "views.blood",
     "    f.camera = v.camera\n    f.camera_before", "    f.camera_before",
     "test", V_CAMERA, ""),
    ("views: the pass that a frame of one named view begins with is not marked", "views.blood",
     "t.marked = mine | SHARED;", "t.marked = SHARED;",
     "test", V_TIME, "milliseconds"),
    ("views: the lamps are there only if the frame's own view has them", "views.blood",
     "g.pack.for_others = [g.pack.for_others[0] || !((x.lit ?? f.lit) is .Nothing), g.pack.for_others[1] || x.parts.shadows]", "g.pack.for_others = [false; 2]",
     "test", V_LESS, "drew.packs"),
    ("views: a lantern's maps are drawn only where the first one looks", "frame_pack.blood",
     "        for x in k.others { sees = sees || x.sees_face(l.position, face, l.radius) }\n", "",
     "test", V_ROUND, "maps are drawn for two views"),
    ("views: the maps of lamps are lent to nobody", "sheets.blood",
     "    if t.lent_of != of {", "    if t.lent_of > 900 {",
     "test", V_ROUND, "light comes through a ball"),
    ("views: each has maps of its own", "sheets.blood",
     ".Maps => (n.casts || n.lends) && !n.beside,", ".Maps => n.casts || n.lends,",
     "test", V_ROUND, "with.held =="),
    ("views: a view's picture is read from the first one", "views.blood",
     "        if all[i].key != view || all[i].seen", "        if all[i].seen",
     "test", V_READ, ""),
    ("frame: a ball is inside out", "solids.blood",
     "core.maths.sin_cos(u * core.maths.TAU)\n        let (sb", "core.maths.sin_cos(0.0 - u * core.maths.TAU)\n        let (sb",
     "test", F_MESH, "assert outward(Solid.ball(2.0)"),
    ("frame: a lamp's priority is not looked at", "shadow_maps.blood",
     "    if a.priority != b.priority { return a.priority > b.priority }\n", "",
     "test", F_ASKS, "assert holds(held, 2) == 1.0"),
    ("frame: a cone only a little larger takes the map", "shadow_maps.blood",
     "const KEEPS: f32 = 1.15", "const KEEPS: f32 = 1.0",
     "test", F_FADE, "assert holds(held, 1) == 1.0"),
    ("frame: everything is drawn into every shadow map", "seen.blood",
     "    if across > radius { return -1 }", "    if across > radius + 1000.0 { return -1 }",
     "test", F_REDRAW, "assert casts >= 3 && casts <= 5"),
    ("frame: what is beside the picture is drawn", "frame_pack.blood",
     "    if across > radius * std.f32.sqrt(l.scale_x * l.scale_x + 1.0) { return false }\n", "",
     "test", F_SEEN, "!seen[i]"),
    ("frame: a cut keeps the camera of the frame before", "frame_pack.blood",
     "(lens, if k.number == 0 { lens } else {", "(lens, if false { lens } else {",
     "test", F_CUT, "assert k.globals[64..128] == k.globals[128..192]"),
    ("frame: a list is made anew each frame", "frame_pack.blood",
     "    k.asks.clear()\n", "    k.asks = []\n",
     "test", F_MEMORY, "heap_budget_exceeded"),
    ("frame: one thing more than there is room for is let through", "frame_pack.blood",
     "if has > most.to_u64() {", "if has > most.to_u64() + 1 {",
     "test", F_BUDGET, 'e.why.contains("2 lamps is over the budget of 1")'),
    ("frame: the picture is moved the way of the jitter and not against it", "frame_pack.blood",
     "lens.near, 0.0 - jx, 0.0 - jy), view))", "lens.near, jx, jy), view))",
     "test", F_JITTER, "-0.3, 0.001)"),
    ("frame: two members of the shader's struct change places", "frame_layout.blood",
     "    from_below: vec4<f32>,\n    sky: vec4<f32>,\n", "    sky: vec4<f32>,\n    from_below: vec4<f32>,\n",
     "test", F_LAYOUT, '"from_below"'),
    ("frame: a thing's motion leaves out that it moved", "frame_shaders.blood",
     "placed(it.before, vec4<f32>(old, 1.0))", "placed(it.now, vec4<f32>(old, 1.0))",
     "test", F_MOTION, "and should have"),
    ("frame: the sky has no motion when the camera turns", "frame_shaders.blood",
     "    out.motion = motion_of((g.view_proj_still * vec4<f32>(way, 0.0)).xyw,", "    out.motion = 0.0 * motion_of((g.view_proj_still * vec4<f32>(way, 0.0)).xyw,",
     "test", F_MOTION, "and should have"),
    ("frame: a cluster leaves out lamps whose light only just reaches it", "frame_shaders.blood",
     "if (dot(d, d) <= ball.w * ball.w) {", "if (dot(d, d) <= ball.w * ball.w * 0.25) {",
     "test", F_LIGHT, "by hand"),
    ("frame: lamps after the thirty-second fall into the first word", "frame_shaders.blood",
     "words[i >> 5u] |= 1u << (i & 31u);", "words[0] |= 1u << (i & 31u);",
     "test", F_LIGHT, "by hand"),
    ("frame: a lamp's light fades to its edge by another curve", "frame_shaders.blood",
     "let w = clamp(1.0 - far * far, 0.0, 1.0);", "let w = clamp(1.0 - far, 0.0, 1.0);",
     "test", F_LIGHT, "by hand"),
    ("frame: roughness is not squared", "frame_shaders.blood",
     "    let a = rough * rough;\n    let a2", "    let a = rough;\n    let a2",
     "test", F_LIGHT, "by hand"),
    ("frame: a material's number loses its second byte", "frame_shaders.blood",
     "let m = u32(s.z * 255.0 + 0.5) + (u32(s.w * 255.0 + 0.5) << 8u);", "let m = u32(s.z * 255.0 + 0.5);",
     "test", F_GLOW, "assert std.f32.abs(seen[i] - glow) < 0.002"),
    ("frame: the exposure is not looked at", "frame_shaders.blood",
     "vec3<f32>(0.0)) * g.jitter.z;", "vec3<f32>(0.0));",
     "test", F_GLOW, "by the curve"),
    ("frame: a pipeline is made while frames are drawn", "frames_bgpu.blood",
     "    s.fill(g.laid()?.works, g.pack, g.stock()?)\n", "    s.fill(g.laid()?.works, g.pack, g.stock()?)\n    if g.pack.number == 9 { let _ = s.device.create_compute_pipeline(label: \"late\", layout: .None, module: s.device.create_shader_module(label: \"late\", source: .Wgsl(\"@compute @workgroup_size(1) fn late() {}\")), entry_point: \"late\") }\n",
     "test", F_PIPES, "assert drew.pipelines == all"),
    ("frame: the frame's bytes are sent to the chip forty times", "frames_bgpu.blood",
     "    s.fill(g.laid()?.works, g.pack, g.stock()?)\n", "    for _ in 0u32..40 { s.fill(g.laid()?.works, g.pack, g.stock()?) }\n",
     "test", F_ASKED, "heap_budget_exceeded"),
    ("frame: a part that did not run is given the time it took when it last did", "frames_bgpu.blood",
     "if drawn & (1u32 << p.to_u32()) == 0 || (p == 8 && metalfx) { continue }", "if (p == 8 && metalfx) || p == 7 { continue }",
     "test", F_TIMES, "t.chip < 60000.0"),
    ("frame: a particle that is not seen is thrown away in its shader", "particles.blood",
     "    out.loose = vec4<f32>(a, 0.0, 0.0, a);\n", "    out.loose = vec4<f32>(a, 0.0, 0.0, a);\n    if (a <= 0.0) { discard; }\n",
     "test", F_DISCARD, 'assert !text.contains("discard")'),
    ("frame: a surface throws a shadow on itself", "frame_shaders.blood",
     'let here = q.z / q.w * 1.003;', 'let here = q.z / q.w * 0.99;',
     "test", F_BEHIND, 'has'),
    ("frame: a grazed surface is moved out by less than the shadow's looks reach", "frame_shaders.blood",
     "(0.7 + 2.0 * length(cross(n, towards)))", "(0.7 + 0.9 * length(cross(n, towards)))",
     "test", F_GRAZED, "the slab has"),
    ("frame: a shadow is there all at once", "frame_shaders.blood",
     'k *= mix(free, held, l.shape.y);', 'k *= mix(free, held, sign(l.shape.y));',
     "test", F_TEN, 'assert now'),
    ("frame: a surface behind the first wall is lit by a cone that has no map", "frame_shaders.blood",
     'let free = 1.0 - smoothstep(ends,', 'let free = max(loose, 1.0) - (1.0 - loose) * smoothstep(ends,',
     "test", F_REACH, 'assert a == 0.0'),
    ("frame: the air behind the first wall is lit by a cone that has no map", "frame_shaders.blood",
     'let free = 1.0 - smoothstep(ends,', 'let free = 1.0 - loose * smoothstep(ends,',
     "test", F_AIR, 'assert below[2]'),
    ("frame: fog is as thin at the picture's corner as in its middle", "frame_shaders.blood",
     '* (to - start) * slant);', '* (to - start));',
     "test", F_FOG, 'and should have come'),
    ("frame: the fog in front of a place is read half a cell too far", "frame_shaders.blood",
     'w - 0.5 / f32(g.cells.z)), 0.0);', 'w), 0.0);',
     "test", F_FOG, 'and should have come'),
    ("frame: the fog of the frame before is looked for where the camera is now", "frame_shaders.blood",
     'let old = g.view_proj_before * vec4<f32>(middle.xyz, 1.0);', 'let old = g.view_proj_still * vec4<f32>(middle.xyz, 1.0);',
     "test", F_STAYS, 'and stands at'),
    ("frame: a mirror looks in the picture before where the camera is now", "mirror.blood",
     'let old = g.view_proj_before * (g.inv_view * vec4<f32>(q, 1.0));', 'let old = g.view_proj_still * (g.inv_view * vec4<f32>(q, 1.0));',
     "test", F_MIRROR, 'under)?[0] > 1.6'),
    ("frame: a rough floor mirrors like a smooth one", "mirror.blood",
     'var strength = 1.0 - smoothstep(0.35, 0.6, rough);', 'var strength = 1.0;',
     "test", F_MIRROR, 'under)?[0] < 0.02'),
    ("frame: glass has no colour", "frame_shaders.blood",
     'seen * s.base * through', 'seen * through',
     "test", F_GLASS, 'assert glass[0] > 0.45'),
    ("frame: glass writes no depth", "lighters.blood",
     '            primitive: solid_faces(), depth_stencil: .Some(nearer_wins()),', '            primitive: solid_faces(), depth_stencil: .Some(where_nothing_is()),',
     "test", F_GLASS, 'assert with == clean'),
    ("frame: a pool's particles are switched off, not faded", "particles.blood",
     '(p.more.y - f32(i)) / p.more.z, 0.0, 1.0)', '(p.more.y - f32(i)) / 0.001, 0.0, 1.0)',
     "test", F_WEIGHT, 'the pool went from'),
    ("frame: rain goes with the camera", "frame_pack.blood",
     'p.travelled.sub(lens.eye).add(half)', 'p.travelled.add(half)',
     "test", F_DROP, 'assert apart(first.x, second.x, 14.0)'),
    ("frame: rain falls straight however fast the camera goes", "frame_pack.blood",
     "p.velocity.sub(goes)", "p.velocity",
     "test", F_LEANS, "near(v.z, 5.0, 0.01)"),
    ("frame: the upscale is told the jitter's x the wrong way", "metalfx.blood",
     's.says[1], 0.0 - jitter[0])', 's.says[1], jitter[0])',
     "test", F_SCALE, 'the upscale is off by'),
    ("frame: the upscale is told the jitter's y the wrong way", "metalfx.blood",
     's.says[2], 0.0 - jitter[1])', 's.says[2], jitter[1])',
     "test", F_SCALE, 'the upscale is off by'),
    ("frame: the upscale is told that nothing moved across", "metalfx.blood",
     'c"setMotionVectorScaleX:"), inner.width.to_f32())', 'c"setMotionVectorScaleX:"), 0.0)',
     "test", F_SCALE, 'the upscale is off by'),
    ("frame: our own upscale takes the jitter's x the wrong way", "upscale.blood",
     "g.inner.xy * vec2<f32>(-0.5, 0.5)", "g.inner.xy * vec2<f32>(0.5, 0.5)",
     "test", F_SCALE, "our own upscale is off by"),
    ("frame: our own upscale takes the jitter's y the wrong way", "upscale.blood",
     "g.inner.xy * vec2<f32>(-0.5, 0.5)", "g.inner.xy * vec2<f32>(-0.5, -0.5)",
     "test", F_SCALE, "our own upscale is off by"),
    ("frame: our own upscale looks for what was kept where the thing goes, not where it was", "upscale.blood",
     "let there = uv + textureLoad(motion", "let there = uv - textureLoad(motion",
     "test", F_SCALE, "our own upscale is off by"),
    ("frame: our own upscale keeps what is like nothing round it", "upscale.blood",
     "let held = select(was, middle + (was - middle) / out_by, out_by > 1.0);", "let held = was;",
     "test", F_GONE, "of it is still there"),
    ("frame: our own upscale goes on over a cut", "frames_bgpu.blood",
     '    if anew {\n        let empty = e.begin_render_pass(label: "forget"', '    if false {\n        let empty = e.begin_render_pass(label: "forget"',
     "test", F_GONE, "== once"),
    ("frame: a cut goes on counting frames, and the jitter with them", "frame_pack.blood",
     "    if f.cut { k.number = 0 }\n    k.passed = core.sixtieths(f.seconds - k.seconds_before)\n    let grains = k.grains + k.passed + f.uncounted.to_f32()\n    k.grains = if k.number == 0 { 0.0 } else if grains >= 65536.0 { grains - 65536.0 } else { grains }\n    if f.uncounted > 0 && k.number > 0 { k.number = k.number.wrapping_add(f.uncounted) }\n    let shape = k.shape ?? k.sizes.inner\n    let lens = f.camera.lens(shape)\n    (lens, if k.number == 0 { lens } else { f.camera_before.lens(shape) }, k.number == 0)\n",
     "    k.passed = core.sixtieths(f.seconds - k.seconds_before)\n    let grains = k.grains + k.passed + f.uncounted.to_f32()\n    k.grains = if k.number == 0 { 0.0 } else if grains >= 65536.0 { grains - 65536.0 } else { grains }\n    if f.uncounted > 0 && k.number > 0 { k.number = k.number.wrapping_add(f.uncounted) }\n    let shape = k.shape ?? k.sizes.inner\n    let lens = f.camera.lens(shape)\n    let cut = f.cut || k.number == 0\n    (lens, if cut { lens } else { f.camera_before.lens(shape) }, cut)\n",
     "test", F_AGAIN, "are not what they were"),
    # What frame.sh itself checks. "frame.sh" runs it for its pictures; "frame.sh times" for its times too, and needs a quiet machine.
    ("frame: the proof's picture is black", "proof_place.blood",
     "near: 0.1, far: 120.0, exposure: 1.0 }", "near: 0.1, far: 120.0, exposure: 0.0 }",
     "frame.sh", "picture", "is FAIL-black"),
    ("frame: the proof has a cone less that asks for a shadow", "proof_place.blood",
     "shadow: .Wanted(1), in_fog: 1.4, contact", "shadow: .Never, in_fog: 1.4, contact",
     "frame.sh", "full", "too little is in it"),
    ("frame: a cut goes on counting frames, as the proof draws it", "frame_pack.blood",
     "    if f.cut { k.number = 0 }\n    k.passed = core.sixtieths(f.seconds - k.seconds_before)\n    let grains = k.grains + k.passed + f.uncounted.to_f32()\n    k.grains = if k.number == 0 { 0.0 } else if grains >= 65536.0 { grains - 65536.0 } else { grains }\n    if f.uncounted > 0 && k.number > 0 { k.number = k.number.wrapping_add(f.uncounted) }\n    let shape = k.shape ?? k.sizes.inner\n    let lens = f.camera.lens(shape)\n    (lens, if k.number == 0 { lens } else { f.camera_before.lens(shape) }, k.number == 0)\n",
     "    k.passed = core.sixtieths(f.seconds - k.seconds_before)\n    let grains = k.grains + k.passed + f.uncounted.to_f32()\n    k.grains = if k.number == 0 { 0.0 } else if grains >= 65536.0 { grains - 65536.0 } else { grains }\n    if f.uncounted > 0 && k.number > 0 { k.number = k.number.wrapping_add(f.uncounted) }\n    let shape = k.shape ?? k.sizes.inner\n    let lens = f.camera.lens(shape)\n    let cut = f.cut || k.number == 0\n    (lens, if cut { lens } else { f.camera_before.lens(shape) }, cut)\n",
     "frame.sh", "again", "a second time differs by"),
    ("frame: no lamp looks at its shadow map", "frame_shaders.blood",
     "if (l.shape.y > 0.0 && on(PART_SHADOWS)) {", "if (l.shape.y > 1000.0 && on(PART_SHADOWS)) {",
     "frame.sh", "shadows", "plainly another"),
    ("frame: the fog that was reckoned is not laid over the picture", "frame_shaders.blood",
     "if (!on(PART_FOG)) { return vec4<f32>(0.0, 0.0, 0.0, 1.0); }", "if (!on(PART_FOG) || g.counts.w != 0u) { return vec4<f32>(0.0, 0.0, 0.0, 1.0); }",
     "frame.sh", "fog", "differs by"),
    ("frame: what the mirror found is not laid on the floor", "frame_shaders.blood",
     "if (on(PART_REFLECTIONS)) {", "if (on(PART_REFLECTIONS) && g.counts.w == 0u) {",
     "frame.sh", "reflections", "differs by"),
    ("frame: particles are counted and not drawn", "frames_bgpu.blood",
     "        if particles > 0 && lights.particles", "        if particles > 1000000 && lights.particles",
     "frame.sh", "rain", "differs by"),
    ("frame: glass is counted and not drawn", "frames_bgpu.blood",
     "let clear_things = k.clear.to > k.clear.from", "let clear_things = k.clear.to > k.clear.from + 1000000",
     "frame.sh", "glass", "differs by"),
    ("frame: MetalFX is looked for where it is not", "metalfx.blood",
     "MetalFX.framework/MetalFX\"", "MetalFX.framework/MetalFY\"",
     "frame.sh", "upscale", "this system has no MetalFX.framework"),
    ("frame: a pipeline is made while the proof's frames are drawn", "frames_bgpu.blood",
     "    s.fill(g.laid()?.works, g.pack, g.stock()?)\n", "    s.fill(g.laid()?.works, g.pack, g.stock()?)\n    if g.pack.number == 9 { let _ = s.device.create_compute_pipeline(label: \"late\", layout: .None, module: s.device.create_shader_module(label: \"late\", source: .Wgsl(\"@compute @workgroup_size(1) fn late() {}\")), entry_point: \"late\") }\n",
     "frame.sh", "steady", "pipelines after each setting"),
    ("frame: the fog has four times the cells", "proof.blood",
     "} else { gfx.Sizes { images: 4 } }", "} else { gfx.Sizes { images: 4, fog: [256, 168, 100] } }",
     "frame.sh times", "time of fog", "of 0.9 ms"),
    # The shade where things touch.
    ("frame: the march to a lamp does not hold what it meets against the surface's own plane", "shade.blood",
     "let out_of = smoothstep(least, least * 1.6, dot(view_at(px + vec2<f32>(0.5), z) - start, out));", "let out_of = 1.0;",
     "test", F_ITSELF, "the floor shades itself"),
    ("frame: the lighting reads the depth of the frame before", "sheets.blood",
     ".{ binding: 2, resource: .TextureView(t.view_of(.Kind, 0, b)) }, .{ binding: 3, resource: .TextureView(depth) },",
     ".{ binding: 2, resource: .TextureView(t.view_of(.Kind, 0, b)) }, .{ binding: 3, resource: .TextureView(t.view_of(.DepthCopy, 0, b)) },",
     "test", F_FOOT, "further than the march goes"),
    ("frame: the march goes three times as far as it was asked to", "shade.blood",
     "let q = start + out * lift + way * (t * reach);", "let q = start + out * lift + way * (t * reach * 3.0);",
     "test", F_FOOT, "further than the march goes"),
    ("frame: whatever is before a surface shades it, however far behind it the surface is", "shade.blood",
     "let thick = reach * 0.25 + 0.004 * z;", "let thick = 100.0;",
     "test", F_FOOT, "further than the march goes"),
    ("frame: a wide lamp's shadow is as soft at its foot as far away", "shade.blood",
     "let part = max(sum / hit, 0.01);", "let part = 0.3;",
     "test", F_WIDE, "the edge is"),
    ("frame: one look that finds something in the way to a wide lamp is taken for all of them", "shade.blood",
     "found == looks", "found >= 1u",
     "test", F_WIDE, "the edge is"),
    ("frame: a wide lamp's shadow is that of a point", "shade.blood",
     "if (hit < 0.02) { return narrow; }", "if (hit < 100.0) { return narrow; }",
     "test", F_WIDE, "the edge is"),
    ("frame: what hides light from all around is looked for in the wrong place down the picture", "shade.blood",
     "let step = vec2<f32>(dir.x, -dir.y);", "let step = vec2<f32>(dir.x, dir.y);",
     "test", F_CORNER, "of its light"),
    ("frame: the light from all around is reckoned hidden and given in full", "frame_shaders.blood",
     "open_now = open_at(pos.xy, ahead);", "open_now = max(open_at(pos.xy, ahead), 1.0);",
     "test", F_CORNER, "at the crate's foot"),
    ("frame: the occlusion's passes run though nothing asks for them", "frame_pack.blood",
     "f.parts.occlusion && f.ambient.hidden_within > 0.0", "f.parts.occlusion || f.ambient.hidden_within > 0.0",
     "test", F_NONE, "passes[10] == -1.0"),
    ("frame: the march to a lamp is not taken", "frame_shaders.blood",
     "> 0.0002 && on(PART_CONTACT)) {", "> 1000.0 && on(PART_CONTACT)) {",
     "frame.sh", "contact", "plainly another"),
    ("frame: no lamp is wide", "frame_shaders.blood",
     "much > FAINT && on(PART_SOFT_SHADOWS)) { held = wide_shadow(", "much > 1000000.0 && on(PART_SOFT_SHADOWS)) { held = wide_shadow(",
     "frame.sh", "soft-shadows", "plainly another"),
    ("frame: the occlusion is drawn and not looked at", "shade.blood",
     "if (!on(PART_OCCLUSION)) { return 1.0; }", "if (!on(PART_OCCLUSION) || g.counts.w != 0u) { return 1.0; }",
     "frame.sh", "occlusion", "plainly another"),
    ("frame: a window that grew keeps the pictures of its old size", "frames_bgpu.blood",
     "if g.sheets is .None || g.pack.sizes.output != size {", "if g.sheets is .None {",
     "test", F_WINDOW, "assert"),
    ("frame: the first frame at a new size leans on the frame before, which had another", "frames_bgpu.blood",
     "    g.asked = sizes.reckoned\n    g.pack.number = 0\n", "    g.asked = sizes.reckoned\n",
     "test", F_WINDOW, "assert"),
    ("frame: what is read of the window has red and blue changed over", "frames_bgpu.blood",
     "    red_first(mut bytes, format)\n", "",
     "test", F_WINDOW, "bytes of 500x300 are not those"),
    ("frame: a large window is enlarged more than MetalFX can", "frame.blood",
     "const ENLARGED_AT_MOST: f32 = 3.0", "const ENLARGED_AT_MOST: f32 = 8.0",
     "test", F_SHOWN_AT, "assert of(5120, 2880)"),
    ("frame: every dot of a window is reckoned, however many there are", "frame.blood",
     "1.0 / ENLARGED_AT_MOST, 1.0)", "1.0, 1.0)",
     "test", F_SHOWN_AT, "width: 1306"),
    ("loose: a mesh counts as there before its last part is laid", "loose.blood", "let there = f.from.to_u64() + f.bytes.len() == f.whole()", "let there = true", "test", Y_PARTS, "corners == 0"),
    ("loose: what lies beyond the yard is taken", "loose.blood", "f.point.to_u64() + f.points.to_u64() > room.points.to_u64() ||", "false ||", "test", Y_FENCE, ""),
    ("drifting: rows that were cut in two are laid twice", "drifting.blood", "let first = if from > begins {", "let first = if false {", "test", "however the bytes of a picture are cut, each row of each copy is laid once, whole and in its place", ""),
    ("drifting: any place may be filled", "drifting.blood", "    if !((i >= small.index && i < small.index + n) || (i >= large.index && i < large.index + m)) {", "    if false {", "test", "what hangs in no place, is no whole row, or stands in without being there is refused", ""),
    ("drifting: the little one is worn though the full one is there", "drifting.blood", "if k < f.instead.len() && f.instead[k] is .Some(x) { return x.index + 1 }", "", "test", D_FULL, ""),
    ("drifting: a little one ends at its edge", "brought.blood", "let b = (a + vec2<i32>(1)) & vec2<i32>(wide - 1);", "let b = a;", "test", D_FULL, "from afar"),
    ("loose: corners begin where the bytes begin", "loose.blood", "(std.num.max(from, points) - points, cut - from, to - from)", "(0, cut - from, to - from)", "test", Y_CUT, ""),
    ("frame: a window with no dots is shown a frame", "frames.blood",
     "    if size.dots() == 0 { k.fills(f.fills)?; k.hangs(f.hangs)?; k.brings(f.brought)?; return false }\n", "",
     "test", F_FOLLOWS, "has no dots"),
    ("frame: the glare is made of all light and not of what shines", "finish.blood",
     "c * (x4 / (1.0 + x4))", "c * (x4 / (0.000001 + x4))",
     "test", F_ROUND, "what is dim has a glare"),
    ("frame: the glare goes to one side", "finish.blood",
     "look(in.uv + vec2<f32>(-2.0 * h.x, 0.0)) +", "look(in.uv + vec2<f32>(9.0 * h.x, 0.0)) +",
     "test", F_ROUND, "to the right, left, down and up"),
    ("frame: the glare is made from a quarter of the dots", "finish.blood",
     "let uv = (in.clip.xy + o) * 4.0 * g.shown.zw;", "let uv = (in.clip.xy + o * 0.35) * 4.0 * g.shown.zw;",
     "test", F_STILL, "dot by dot its glare"),
    ("frame: a bright dot has as much glare as it has light", "finish.blood",
     "/ (1.0 + max(c.r, max(c.g, c.b)) * g.jitter.z);", ";",
     "test", F_STILL, "a hundred times the light"),
    ("frame: contrast turns about white", "finish.blood",
     "return 0.18 * pow(c / 0.18,", "return pow(c,",
     "test", F_GRADE, "by hand"),
    ("frame: the shadows' tint goes on the lights", "finish.blood",
     "mix(g.shadows_tint.rgb, g.lights_tint.rgb, high)", "mix(g.lights_tint.rgb, g.shadows_tint.rgb, high)",
     "test", F_GRADE, "by hand"),
    ("frame: the vignette's middle is the picture's corner", "finish.blood",
     "let q = uv - vec2<f32>(0.5);", "let q = uv;",
     "test", F_GRADE, "by hand"),
    ("frame: the grain is the same in every frame", "finish.blood",
     "vec3<u32>(vec2<u32>(px), u32(g.star_more.z + 0.002))", "vec3<u32>(vec2<u32>(px), 7u)",
     "test", F_GRAIN, "off the next frame"),
    ("frame: the glare's passes run with no glare asked for", "finish.blood",
     "f.parts.bloom && f.bloom.strength > 0.0", "f.parts.bloom || f.bloom.strength > 0.0",
     "test", F_NO_GLARE, "passes[11] == -1.0"),
    # The mirror's second pass.
    ("frame: what a rough floor mirrors is as sharp as on a smooth one", "mirror.blood",
     "let wide = clamp(1.2 * ray.z", "let wide = clamp(0.0 * ray.z",
     "test", F_BLUR, "rims are"),
    ("frame: the mirror keeps nothing of the frame before", "mirror.blood",
     "return mix(held, now, g.fog_low.w);", "return now;",
     "test", F_SETTLED, "with single rays"),
    ("frame: the mirror keeps what it showed, whatever is seen now", "mirror.blood",
     "let held = clamp(textureSampleLevel(mirror_before, smooth_sampler, uv, 0.0), now - spread, now + spread);", "let held = textureSampleLevel(mirror_before, smooth_sampler, uv, 0.0) + spread * 0.0;",
     "test", F_AWAY, "after the box has gone"),
    # A picture for the glow, the water's size, thin things.
    ("frame: a picture of the glow is not looked at", "frame_shaders.blood",
     "if (m.pictures.z > 0u) { shine =", "if (m.pictures.z > 9999u) { shine =",
     "test", F_GLOW_PICTURE, "where the picture says"),
    ("frame: the water's size is not looked at", "frame_shaders.blood",
     "let k = m.repeats.y;", "let k = 1.0;",
     "test", F_WATER, "off the full size's picture"),
    ("frame: a thin sheet stands in its own shadow", "frame_shaders.blood",
     "let b = arrives(lamps[i], p, -n, 1.0);", "let b = arrives(lamps[i], p, n, 1.0);",
     "test", F_THIN, "by hand"),
    ("frame: a thin sheet gives on the light whatever way it falls", "frame_shaders.blood",
     "let b = arrives(lamps[i], p, -n, 1.0);\n                out.thrown += b.light * base * (thin_now * (1.0 - metal) * max(dot(-n, b.towards), 0.0) / PI);", "let b = arrives(lamps[i], p, -n, 1.0);\n                out.thrown += b.light * base * (thin_now * (1.0 - metal) * 1.0 / PI);",
     "test", F_THIN, "by hand"),
    # Pools that are born in a place, sway and blink.
    ("frame: what is born falls twice as fast as it is told", "particles.blood",
     "0.5 * p.own.y * age * age", "0.0 * p.own.y * age * age",
     "test", F_BORN, "off its way"),
    ("frame: what sways does so by the numbers its place is made from", "particles.blood",
     "let turn = o * 6.2831853;", "let turn = h * 40.0;",
     "test", F_EVEN, "the strips have"),
    ("frame: all that blinks blinks together", "particles.blood",
     "(0.7 + 0.6 * h.x) + h.y)), 4.0)", "1.0)), 4.0)",
     "test", F_BLINKS, "when none blinks"),
    ("frame: a flame is there at once when it is born", "particles.blood",
     "there *= smoothstep(0.0, 0.12, gone) * smoothstep(0.2, 1.0 + size, length(to_eye));", "there *= smoothstep(0.2, 1.0 + size, length(to_eye));",
     "test", F_JUMP, "of light and the one before"),
    ("frame: rain falls through a roof", "particles.blood",
     "&& under_roof(", "&& false && under_roof(",
     "test", F_ROOF, "of the light it has with no roof"),
    ("frame: a roof keeps the rain off what is over it", "particles.blood",
     "if (up > 0.0 && abs(dot(q, across))", "if (abs(dot(q, across))",
     "test", F_ROOF, "of the light it has with no roof"),
    ("frame: the wind blows no rain in under a roof", "frame_pack.blood",
     "leans(p.velocity.x, p.velocity.y)", "0.0 * leans(p.velocity.x, p.velocity.y)",
     "test", F_ROOF, "of the light it has with no roof"),
    ("frame: only the first roof is asked", "particles.blood",
     "i < u32(roofs[0].x)", "i < min(u32(roofs[0].x), 1u)",
     "test", F_ROOF, "of the light it has with no roof"),
    ("frame: what is born under a roof is not seen", "particles.blood",
     "(look > 4.5 && !born)) && under_roof", "(look > 4.5)) && under_roof",
     "test", F_ROOF, "bare * 0.02"),
    ("frame: a ring asks where its drop was", "particles.blood",
     "select(place.y, p.shift.w, look > 0.5 && look < 1.5)", "select(p.corner.y, p.corner.y, look > 0.5)",
     "test", F_RING, "under a roof"),
    # What came with the look: the lens, skies, the far light, planar mirrors, flesh, pictures of particles, a game's own shaders.
    ("look: what is sharp throws its light over what is soft", "optics.blood",
     " * smoothstep(0.25, 0.75, wide * high);", ";",
     "test", L_LENS, "set to its ten metres"),
    ("look: the camera's movement counts as the things'", "optics.blood",
     "of_camera * g.shutter.x + (all - of_camera) * g.shutter.y", "all * g.shutter.y",
     "test", L_STREAK, "only things are to be drawn out"),
    ("look: a box does not shut the sky out", "sky.blood",
     "1.0 - b.half_shuts.w * smoothstep", "1.0 - 0.0 * smoothstep",
     "test", L_SKY, "in a box that shuts the sky out"),
    ("look: a sky lies mirrored", "sky.blood",
     "0.5 - atan2(d.x, d.z)", "0.5 + atan2(d.x, d.z)",
     "test", L_SKY, "a mirror turned to the light"),
    ("look: a dull surface has too much of the sky's sides", "dome.blood",
     "0.1591549 * n.y", "0.2387324 * n.y",
     "test", L_ROUND, "and by hand"),
    ("look: a sky of any shape is taken", "dome.blood",
     "wide != high * 2 || ", "",
     "test", L_HDR, "is 20 by 8 dots"),
    ("look: what stands behind a mirror is seen in it", "planar.blood",
     "+ k * d\n", "+ k * (d - 1.0)\n",
     "test", L_BEHIND, "before the mirror a thing is drawn"),
    ("look: a mirror lies on what is before it too", "planar.blood",
     "(1.0 - smoothstep(0.03, 0.06, abs(dot(d, m.way.xyz))))", "1.0",
     "test", L_GLASS, "at) < 0.01"),
    ("look: a mirror is as sharp on a rough surface", "planar.blood",
     "let wide = 1.2 * rough * rough", "let wide = 0.0 * rough * rough",
     "test", L_GLASS, "in a rough mirror"),
    ("a wide cone with no map is lit within a ball that is too small", "frame_pack.blood",
     "(l.reach * 1.06 + 0.6) / c)", "l.reach + 1.0)",
     "test", F_BALL, "its ball of"),
    ("a dark lamp is lit like any other", "frame_pack.blood",
     "        let l = f.lamps[i]\n        if l.is_dark() { continue }\n", "        let l = f.lamps[i]\n",
     "test", F_DARK, "a dark lamp: 1 lit"),
    ("a dark lamp's map is drawn", "frame_pack.blood",
     "            if l.is_dark() { continue }\n            let .Cone", "            let .Cone",
     "test", F_DARK, "a dark lamp: 0 lit, 1 maps drawn"),
    ("a dark lamp keeps its map from one that shines", "frame_pack.blood",
     "if l.is_dark() { k.asks.push(Asks { lamp: l.id, priority: 0, size: 0.0, maps: wants }); continue", "if l.is_dark() { k.asks.push(Asks { lamp: l.id, priority, size: 1.0, maps: wants }); continue",
     "test", F_DARK, "k.held[0].lamp == .Some(7)"),
    ("look: a glow's picture is lost under a surface function", "own_shaders.blood",
     "select(vec3<f32>(1.0), s.shine, m.own_glow.w > 1.5)", "vec3<f32>(1.0)",
     "test", L_GLOWS, "with a picture: true"),
    ("look: a surface with no picture of its glow glows as the first picture", "own_shaders.blood",
     "s.shine, m.own_glow.w > 1.5)", "s.shine, m.own_glow.w > 0.5)",
     "test", L_GLOWS, "with a picture: false"),
    ("look: a window asks for the picture's last look and not for its own", "own_shaders.blood",
     "if if n.window { x.last_window[c] is .Some(_) || w.window_format is .None } else { x.last[c] is .Some(_) } { continue }", "if x.last[c] is .Some(_) { continue }",
     "test", "nothing is compiled again while the same is shown: every kind of shader of a game's own, every curve and light, in a window, for a film and as a picture", "three frames more, and"),
    ("look: a fault is said with the line of the whole text", "own_shaders.blood",
     '"line ${line - first}"', '"line $line"',
     "test", L_OWN, "does not say `line 3`"),
    ("look: what names a refused shader is not drawn", "seen.blood",
     " && k.shaders[s.index.to_u64()] { s.index", " { s.index",
     "test", L_OWN, "the picture is another"),
    ("look: the last look has the whole picture's light and not the dot's", "own_shaders.blood",
     "let made = last_look(at, shown);", "let made = last_look(at, shown * 0.5);",
     "test", L_LAST, "on the wall it answers"),
    ("look: every frame is drawn in the wide form", "lighters.blood",
     "-> bool { f.domed() ||", "-> bool { true || f.domed() ||",
     "test", L_PLAIN, "!f.is_wide()"),
    ("look: the plain form asks for the sky", "frame_shaders.blood",
     "if (WIDE && !on(PART_SKY)) { return even * under_open(p); }", "if (!on(PART_SKY)) { return even * under_open(p); }",
     "test", L_PLAIN, "in the plain form too"),
    ("look: a far light's box follows the camera by less than a dot", "star.blood",
     "std.f32.floor(c.dot(side) / dot) * dot", "c.dot(side)",
     "test", L_BOXES, "went on by"),
    ("look: a far light's map is drawn in every frame", "star.blood",
     "if b.shows != k.star[at].shows {", "if true {",
     "test", L_STAR, "nothing moved and"),
    ("look: a far light's shadow is as sharp from any height", "star.blood",
     "* wide * 0.5 / dot_wide, 1.5, 90.0)", "* 0.0 / dot_wide, 1.5, 90.0)",
     "test", L_STAR, "the shadow's edge is"),
    ("look: a far light shines through a roof into the fog", "star.blood",
     "if (loose < 0.5) { return textureSampleCompareLevel(star_maps, shadow_sampler, at.xy, i, at.z + bias); }", "if (loose < 0.5) { return 1.0; }",
     "test", L_STAR_MORE, "under a board"),
    ("look: flesh of any thickness lets light through", "flesh.blood",
     "exp(-vec3<f32>(max(metres, 0.0))", "exp(-vec3<f32>(0.0)",
     "test", L_THIN, "through 6 mm"),
    ("look: light does not go round the edge", "flesh.blood",
     "let w = inside_now * (0.5 * skin_now);", "let w = inside_now * 0.0;",
     "test", L_FLESH, "times the red"),
    ("look: a particle's picture has no holes", "particles.blood",
     "        a *= c.a;\n", "",
     "test", L_PICTURE, "the light is"),
    # A frame has only what it needs, and its dots follow the time.
    ("needs: clear air has its pictures and its passes", "needs.blood",
     "fog: f.parts.fog && f.has_fog()", "fog: f.parts.fog",
     "test", N_FREE, "assert g.needs"),
    ("needs: how smooth a picture makes a thing is not asked", "needs.blood",
     "m.rough - 0.5 * images.lean_down(p)", "m.rough",
     "test", N_FREE, "a picture that makes a dull thing smooth"),
    ("needs: a part that nobody asked for has a picture", "sheets.blood",
     ".Corners => n.corners,", ".Corners => true,",
     "test", N_TABLE, "the table is"),
    ("needs: a picture more is made than is counted", "sheets.blood",
     "for x in p { let made = x.texture(s.device);", "for x in p { let _ = x.texture(s.device); let made = x.texture(s.device);",
     "test", N_CHIP, "pictures and the table counts"),
    ("needs: what another place needed is still there in the next", "sheets.blood",
     "if at_once || t.parts[i].idle > KEPT_FOR { goes.push(i) }", "if t.parts[i].idle > KEPT_FOR { goes.push(i) }",
     "test", N_CHIP, "pictures and the table counts"),
    ("needs: what a frame does without is never given back while one plays", "sheets.blood",
     "if at_once || t.parts[i].idle > KEPT_FOR { goes.push(i) }", "if at_once { goes.push(i) }",
     "test", N_CHIP, "pictures more than are needed"),
    ("needs: a shader is made for whoever does not ask", "kits.blood",
     "    if n.settle && k.settle is .None", "    if k.settle is .None",
     "test", N_MADE, "made nothing"),
    ("needs: lamps that light nothing have their maps drawn", "frame_pack.blood",
     "let unseen = f.lit is .Nothing && !k.needs.casts", "let unseen = false",
     "test", N_OWN, "assert (drew.packs.asked == 0)"),
    ("needs: a place with no shadow has shadow maps", "sheets.blood",
     ".Maps => (n.casts || n.lends) && !n.beside,", ".Maps => true,",
     "test", N_TABLE, "the table is"),
    ("needs: only a cone asks for shadow maps", "needs.blood",
     "if l.shadow is .Wanted(_) && f.parts.shadows", "if l.shadow is .Wanted(_) && l.kind is .Cone { .. } && f.parts.shadows",
     "test", N_TABLE, "the table is"),
    ("needs: new shadow maps are taken to hold what the old ones did", "frames_bgpu.blood",
     "{ g.pack.forgets_maps() }", "{}",
     "test", N_AGAIN, "with its maps made again"),
    ("needs: a game's own light is given the lantern's light and not its shadow", "short.blood",
     "WIDE_FORM, GLOBALS_WGSL, FULL_WGSL, shade_text()", "WIDE_FORM.replace(\"true\", \"false\"), GLOBALS_WGSL, FULL_WGSL, shade_text()",
     "test", R_OWN, "no ball throws a shadow"),
    ("needs: finer dots are left out for whoever asks for the depth", "needs.blood",
     "n.samples = if f.finer && !n.looks_round { 4 }", "n.samples = if f.finer && !n.looks_round && !n.read { 4 }",
     "test", N_READS, "is another when somebody will read"),
    ("needs: what one thing's glow is less by is lost where the game lights", "short.blood",
     "materials[m].pictures.z > 0u || materials[m].pictures.w > 0u", "materials[m].pictures.z > 0u",
     "test", N_DIMS, "with air"),
    ("steady: a step that was too much is tried again at once", "steady.blood",
     "        s.alone = s.alone_was\n", "        s.alone = 0\n",
     "test", S_TURNS, "changes in ten minutes"),
    ("steady: it waits no longer the second time", "steady.blood",
     "{ std.num.min(s.alone_was * 2, LEFT_ALONE_MOST) }", "{ LEFT_ALONE }",
     "test", S_TURNS, "changes in ten minutes"),
    ("steady: one late frame is a reason", "steady.blood",
     "    all[n * 3 / 4]\n", "    all[n - 1]\n",
     "test", S_STAYS, "13.0 * 0.9"),
    ("steady: the dots come back all at once", "steady.blood",
     "    let to = s.step - 1\n    s.goes(to)", "    let to: u32 = 0\n    s.goes(to)",
     "test", S_BACK, "< 1.16"),
    ("steady: a picture to be looked at has the window's dots", "frames_bgpu.blood",
     "    s.reckons(mut g, f.reckon.most)?\n    s.prepare_all(mut g, f, false, false)?", "    let dots = g.dots(f)\n    s.reckons(mut g, dots)?\n    s.prepare_all(mut g, f, false, false)?",
     "test", S_WINDOW, "> 590000"),
    ("steady: a change of dots forgets the light of the frames before", "pace.blood",
     "    g.pack.sizes = to\n", "    g.pack.sizes = to\n    g.anew = true; g.pack.number = 0\n",
     "test", S_WINDOW, "a change of dots moved the picture"),
    ("steady: no frame's marks are sent for", "pace.blood",
     "    if p.is[gone] == 1 {", "    if p.is[gone] == 9 {",
     "test", S_CLOCK, "s.timed > 40"),
    # The steps of quality, and what the parts cost.
    ("quality: a lower step is enlarged past what the scaler takes", "quality.blood",
     "side_at(s.output.width, 1.0 / ENLARGED_AT_MOST)", "1",
     "test", F_STEPS, "s.output.width"),
    ("quality: a low step puts on what the game has off", "quality.blood",
     "let out = p\n    if step < 3", "let out = Parts {}\n    if step < 3",
     "test", F_STEPS, "off.at_quality(step)"),
    ("quality: a wide lamp's shadow takes all its looks", "shade.blood",
     "select(WIDE_LOOKS, WIDE_LOOKS / 2u, on(PART_FEWER_SOFT));\n    let taps = select(WIDE_TAPS, WIDE_TAPS / 2u, on(PART_FEWER_SOFT))", "WIDE_LOOKS;\n    let taps = WIDE_TAPS",
     "test", F_FEWER, "the shadow: 0 dots changed"),
    ("quality: a mirror takes all its looks", "mirror.blood",
     "select(MIRROR_LOOKS, MIRROR_LOOKS / 2u, on(PART_FEWER_RAYS))", "MIRROR_LOOKS",
     "test", F_FEWER, "the mirror: 0 dots changed"),
    ("cards: a band of a card is worked out and never the next", "cards.blood",
     "{ g.cards.next[i] + many.to_u32() }", "{ g.cards.next[i] }",
     "test", "a card is worked out once, or a band of it in each picture and all of it after a cut", "the number of the cards goes"),
    ("turning: it is spread twice as far as it turns", "turning.blood",
     "f32(looks) - 0.5) * arc)", "f32(looks) - 0.5) * 2.0 * arc)",
     "test", "a spoke that turns is spread along its arc and no further, its rim stays where it is, and what stands behind it stays as it was", "where it does not come"),
    ("turning: a part of a model turns about the model's middle", "turning.blood",
     "let inside = span.centre.length() <= 1.1 * span.radius", "let inside = span.centre.length() <= 100.0 * span.radius",
     "test", "a wheel that is a part of a car turns about its own hub and not about the car's middle, also while the car goes, and a blade about its root", "beside its hub"),
    ("turning: whatever is near its middle is taken for a part of it", "turning.blood",
     "return dot(off, off) < 1.0 + 0.01 * dot(long, long);", "return true;",
     "test", "a spoke that turns is spread along its arc and no further, its rim stays where it is, and what stands behind it stays as it was", "the ball that stands behind"),
    ("glass: what it mirrors comes back as dull light", "frame_shaders.blood",
     "(l.thrown * (1.0 - m.wet.z) + l.mirrored", "(l.thrown * (1.0 - through) + l.mirrored",
     "test", "clear glass has no dull light of its own, also for one who looks along it, and half clear glass has half of it", "seen along its face"),
    ("skins: half a clear skin shines as a whole one", "frame_shaders.blood",
     "+ sheen * over_now.x;", "+ sheen;",
     "test", "a clear skin gives what is dull a sheen of its own under a lamp, of the lamp's colour, and the colour under it stays", "half a skin adds"),
    ("skins: the skin mirrors what is shut out", "frame_shaders.blood",
     "(open_now * (1.0 - over_now.z) * f)", "(open_now * f)",
     "test", "what is shut out from a surface is not mirrored in it, nor in the skin over it, and a lamp still is", "metal in even light is"),
    ("soft noise: from one cell to the next it jumps", "own_shaders.blood",
     "(i + f * f * (3.0 - 2.0 * f) + 0.5) / 64.0", "(i + f * f * (3.0 - 2.0 * f) * 0.5 + 0.5) / 64.0",
     "test", "the soft noise of a surface is one that runs on without a step, over the rims of its cells and where its box begins again, and is not flat", "a hundredth of a cell on from"),
    ("paint: when the list of things grows, what paints goes on looking at the old one", "goods.blood",
     "let t = x; s.regroup(mut t, g.stock()?); g.sheets = .Some(move t)", "g.sheets = .Some(move x)",
     "test", "what paints knows whose a dot is, in the thing's own metres, also when the list of things has grown since", ""),
    ("wind: what sways stands still", "wind.blood",
     "let push = k * h * much", "let push = 0.0 * k * h * much",
     "test", "wind moves the top of what sways and not its foot, and nothing that does not", "the wind moves"),
    ("quality: the cost of the fog is taken with the fog on", "quality.blood",
     "5 => p.fog = false,", "5 => {}",
     "test", F_COSTED, "fog costs what another part does"),
    ("quality: a layer that times nothing tells costs", "quality.blood",
     "if ms < 0.0 { fail", "if ms < -99.0 { fail",
     "test", F_COSTS, "nobody took"),
    ("lantern: two of its maps are the wrong way about", "shade.blood",
     "select(1u, 0u, way.x > 0.0)", "select(0u, 1u, way.x > 0.0)", "test", R_SIDES, "light comes through a ball"),
    ("lantern: a map of 16 bits begins as near as one of 32", "shadow_maps.blood",
     "std.f32.max(least, reach * 0.003)", "least", "test", "a place at the end of a lamp's reach is known in its map to less than a look allows for, whatever the lamp", "of the way"),
    ("lantern: a map ends where the next begins", "shadow_maps.blood",
     "const FACE_RIM: f32 = 8.0", "const FACE_RIM: f32 = 0.0", "test", "a look into a lantern's map from where the next one begins, six dots to the side, still falls on that map, however fine it is", "the next map begins"),
    ("lantern: every map has all that stands about", "frame_pack.blood",
     "face_holds(its_face, side, l.radius, p.sub(l.position), r)", "0", "test", R_RESTS, "of the balls"),
    ("lantern: a map is drawn that lights nothing seen", "frame_pack.blood",
     "        if sees { seen |= 1 << face }", "        if sees || true { seen |= 1 << face }", "test", R_UNSEEN, "k.packs.redrawn <= 5"),
    ("lantern: one has a part of its maps", "shadow_maps.blood",
     "        if free < a.maps { continue }\n", "", "test", R_POOL, "maps_of(held, lamp) == 0"),
    ("lantern: its shadow comes slowly when one turns to it", "shadow_maps.blood",
     "if cut || a.at_once { 1.0 }", "if cut { 1.0 }", "test", R_COMES, "k.held[0].weight == 1.0"),
    ("lantern: one that is behind one's back gives its maps away", "frame_pack.blood",
     "if round && maps_of(k.held, l.id) > 0 {", "if false {", "test", R_COMES, "k.packs.redrawn == 0"),
    ("lantern: what stands near it throws a hard shadow", "shade.blood",
     "i % 2u == 1u)\", \"0.985\"", "i % 2u == 1u)\", \"0.85\"", "test", R_POST, "a post 0.3 m from the lamp"),
    ("lantern: a wide one is a point", "frame_shaders.blood",
     "much > FAINT && on(PART_SOFT_SHADOWS)) { held = wide_round(", "much > 1000000.0 && on(PART_SOFT_SHADOWS)) { held = wide_round(", "test", R_WIDE, "dots lie on a soft edge"),
    ("lantern: haze knows nothing of its shadows", "frame_shaders.blood",
     "} else if (WIDE && l.shape.y > 0.0 && on(PART_SHADOWS)) {", "} else if (WIDE && loose > 0.5 && l.shape.y > 0.0 && on(PART_SHADOWS)) {", "test", R_HAZE, "the haze behind a board"),
    ("lantern: the ones behind one's back come first", "frame_pack.blood",
     "k.far_from(lens, centre, radius, if round { radius * 0.5 } else { 0.0 })", "k.far_from(lens, centre, radius, 0.0)", "test", R_AMONG, "the maps went to"),
    ("lantern: those with none are named in any order", "frame_pack.blood",
     "            if next is .Some(x) && !a.before(x) { continue }\n", "", "test", R_AMONG, "is named before nearer ones"),
    # What stands is told once, and coarser meshes.
    ("stand: a group's number forgets the colours in it", "stand.blood",
     "for x in [t.tint.r, t.tint.g, t.tint.b, t.lit, t.coarse] {", "for x in [t.lit, t.coarse] {",
     "test", T_BIT, "are others when it stands"),
    ("stand: of two in one place the one that is met first is seen", "seen.blood",
     "if ordered { continue }", "if true { continue }",
     "test", T_BIT, "are others when it stands"),
    ("stand: a thing that stands is where it was before the last", "stand.blood",
     "for i in 0..b.things.len() { put_thing(mut k.fresh, b.things[i], false,", "for i in 0..b.things.len() { put_thing(mut k.fresh, Thing { now: b.things[0].now, ..b.things[i] }, false,",
     "test", T_BIT, "are others when it stands"),
    ("stand: a group that is partly in the view is all in it", "seen.blood",
     "if ahead >= l.near + radius && across <= 0.0 - wide && along <= 0.0 - high { 1 } else { 0 }", "1",
     "test", T_SIDES, "wrongs"),
    ("coarser: a mesh loses its triangles in another order", "fewer.blood",
     "const SHARE: f32 = 0.42", "const SHARE: f32 = 0.43",
     "test", C_BYTES, "marks != "),
    ("coarser: a round thing has a hole where it begins", "coarser.blood",
     "let grid = 50000.0 / radius", "let grid = 1000000000.0 / radius",
     "test", C_CLOSED, "NotFound"),
    ("coarser: made a little at a time a mesh has one and no more", "coarser.blood",
     "if all[c.at].goes_coarser(mut chain, work) {", "if all[c.at].goes_coarser(mut chain, work) && all[c.at].coarser.is_empty() {",
     "test", C_BITS, "a.len() == b.len()"),
    ("coarser: made a little at a time it is made at once", "coarser.blood",
     "        if all[c.at].goes_coarser(mut chain, work) {", "        if all[c.at].goes_coarser(mut chain, work * 100000) {",
     "test", C_BITS, "steps of"),
    ("coarser: a mesh says that it is not off at all", "coarser.blood",
     "s.coarser.push(Coarser { solid: s.from_soup(l.soup), errors: [l.errors[0], l.errors[1], l.errors[2]],", "s.coarser.push(Coarser { solid: s.from_soup(l.soup), errors: [0.0, 0.0, 0.0],",
     "test", C_HONEST, "c.errors[0]"),
    ("coarser: a thing that must never be coarser is", "seen.blood",
     "span.coarser > 0 && t.coarse > 0.0 && r > 0.0 { t.coarse * own / r }", "span.coarser > 0 && r > 0.0 { std.f32.max(t.coarse, 1.0) * own / r }",
     "test", C_WHICH, "with none"),
    ("coarser: polished metal is as coarse as plaster", "coarser.blood",
     "l.errors[kind.to_u64()]", "l.errors[0]",
     "test", C_WHICH, "as coarse as plaster"),
    ("coarser: what has holes loses them", "coarser.blood",
     "if m.cut > 0.0 || m.clear > 0.0 { NO_KIND }", "if m.clear > 0.0 { NO_KIND }",
     "test", C_WHICH, "0.5 0.0 0.8: "),
    ("coarser: a map is drawn from the finest however far the lamp is", "frame_pack.blood",
     "casting: true, eye, dots: f.asks(dots) }", "casting: true, eye, dots: 0.0 }",
     "test", C_WHICH, "cast[1]"),
    ("coarser: a far thing is so coarse that one sees it", "coarser.blood",
     "l.shape * 2.0) }) > may { return fine }", "l.shape * 2.0) }) > may * 12.0 { return fine }",
     "test", C_WALK, "of 100,000 dots"),
    ("stand: what stands and is hidden from a view is in it", "seen.blood",
     "if to == LEFT_OUT || r.hidden_in & asked.bit != 0 || (asked.casting && r.casts == 0) { continue }", "if to == LEFT_OUT || (asked.casting && r.casts == 0) { continue }",
     "test", T_VIEWS, "are others when it stands"),
    ("stand: a view beside the first has what moves in the place of what stands", "frame_pack.blood",
     "    k.first_mover = of.first_mover\n", "",
     "test", T_VIEWS, "are others when it stands"),
    ("stand: a screen that stands is not looked for", "views.blood",
     "    for i in stands.here {\n", "    for i in stands.here {\n        if true { break }\n",
     "test", T_VIEWS, "and the screen is the fourth"),
    ("coarser: every view goes by the dots of the whole picture", "views.blood",
     "output: out, fog: [cells_of", "output: Size { height: all.output.height, ..out }, fog: [cells_of",
     "test", C_VIEWS, "triangles: "),
    ("hung: a thing on joints has no way behind it", "hung.blood",
     "first.push((now, before, dyes))", "first.push((now, now, dyes))",
     "test", H_SAME, "motion"),
    ("hung: a shadow map does not see that somebody stands otherwise", "seen.blood",
     "let x = k.stamps[t.pose.to_u64() - 1]", "let x = 7u64",
     "test", H_SAME, "light"),
    ("hung: a view beside the first knows no pose", "frame_pack.blood",
     "    std.mem.swap(mut k.sorting, mut of.sorting)\n    std.mem.swap(mut k.stamps, mut of.stamps)\n    k.spans.clear()", "    std.mem.swap(mut k.sorting, mut of.sorting)\n    k.stamps = Vec.filled(of.stamps.len(), 7u64)\n    k.spans.clear()",
     "test", H_VIEWS, "from those of one"),
    ("coarser: who is far off throws the shadow of the finest mesh", "seen.blood",
     "std.f32.max(may, t.cast * MAP_PARTS)", "may",
     "test", C_CASTS, "cast[1] < cast[0]"),
    ("coarser: a map stays coarse when one comes up to somebody", "seen.blood",
     "shows = mixed(shows, m.cast.to_bits() >> 22); ", "",
     "test", C_CASTS, "cast[1] < cast[0]"),
    ("hung: more joints than there was room for are written past the end", "goods.blood",
     "while sizes.bones.to_u64() < many { sizes.bones *= 2 }", "",
     "test", H_ROOM, ""),
    ("coarser: a knee loses its corners", "fewer.blood",
     "const LEVER: f32 = 0.08", "const LEVER: f32 = 0.00001",
     "test", C_KNEE, "is off by"),
    ("hung: everybody has the colours of the first", "hung.blood",
     "now, before, dyes]", "now, before, first[0].2]",
     "test", H_DYES, "in the colour of"),
    ("coarser: a frame that wants none still has them", "seen.blood",
     "if f.coarse > 0.0 { dots / f.coarse } else { 0.0 }", "dots / std.f32.max(f.coarse, 1.0)",
     "test", C_WALK, "triangles[3] == triangles[0]"),
]

# The tests that draw on the chip: of the small path, of the deferred one, of the window, of the shade, of the glare and grade, of the mirror, of the pools, of quality, of the words, of figures, of brought surfaces, five of a film, fifteen of the looks (sky, sun, lens, streaks, mirrors, skin, shaders), three of things that a game shows, sixteen of several views, ten of what a frame needs, four more of lamps to all sides, and two of dots that follow the time. One door leads all of them to it
# (`Door.open`). With no adapter every one of them must fail; none may be skipped.
ON_CHIP = 11 + 19 + 1 + 6 + 7 + 3 + 6 + 2 + 5 + 5 + 4 + 5 + 15 + 3 + 10 + 2 + 16 + 4 + 3 + 1 + 2 + 2 + 1


def run(args):
    p = subprocess.run(args, env=ENV, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def failures(out):
    """Each failed test's name, with the text blood printed under it."""
    found, name, lines = {}, None, out.splitlines()
    for i, line in enumerate(lines):
        if line.startswith("gfx.") and " (depth" in line:
            name = line.split(" (depth")[0][len("gfx."):]
            if i + 1 < len(lines) and lines[i + 1].lstrip().startswith("fail "):
                found[name] = ""
            else:
                name = None
        elif name is not None:
            found[name] += line + "\n"
    return found


def fired(text):
    """The failure text of one test, with the source line of the assert that fired put after it."""
    m = re.search(r"\((pkg/gfx/src/[a-z_]+\.blood):(\d+)\)", text)
    if not m:
        return text, ""
    lines = open(m.group(1)).read().split("\n")
    n = int(m.group(2))
    line = lines[n - 1].strip() if 0 < n <= len(lines) else ""
    return text + line + "\n", f"{os.path.basename(m.group(1))}:{n}: {line}"


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else ""
    part, parts = (int(x) for x in sys.argv[2].split("/")) if len(sys.argv) > 2 else (1, 1)
    survived = 0
    ran = 0
    scratch = "pkg/gfx/out/plant"
    for i, (what, name, find, put, kind, catcher, words) in enumerate([p for p in PLANTS if re.search(only, p[0])]):
        if i % parts != part - 1:
            continue
        path = SRC + name
        clean = open(path).read()
        if clean.count(find) != 1:
            print(f"STALE  {what}: the text to change occurs {clean.count(find)} times in {name}")
            survived += 1
            ran += 1
            continue
        ran += 1
        try:
            open(path, "w").write(clean.replace(find, put))
            if kind in ("run", "run-fault"):
                os.makedirs(scratch, exist_ok=True)
                code, out = run(["blood", "build", "gfx.look.main", "--release", "-o", scratch + "/look"])
                if code == 0:
                    code, out = run([scratch + "/look", "--out", scratch] + (["--fault", "no-light"] if kind == "run-fault" else []))
                    out = out.strip() + f" [exit {code}]"
                if kind == "run":
                    # The program, run with no fault asked for, must itself say that its picture is black.
                    caught = catcher in out and out.endswith("[exit 3]")
                else:
                    # look.sh's own proof is "--fault no-light exits 3": a program that no longer does is caught by it.
                    caught = "check=FAIL-black" in out and not out.endswith("[exit 3]")
                why = out.splitlines()[-1][:150] if out else ""
                others = ""
            elif kind.startswith("frame.sh"):
                # The one check that is named, red, and no other of frame.sh's.
                code, out = run(["pkg/gfx/tools/frame.sh"] + ([] if kind.endswith("times") else ["--no-time"]))
                red = [l[3:].strip() for l in out.splitlines() if l.startswith("NO ")]
                caught = code == 1 and len(red) == 1 and red[0].startswith(catcher + ":") and words in red[0]
                why = "; ".join(red)[:200] or out.strip().splitlines()[-1][:200]
                others = f"  (red in all: {len(red)})"
            else:
                code, out = run(["blood", "test", "pkg/gfx"])
                failed = failures(out)
                at = {name: fired(text)[1] for name, text in failed.items()}
                failed = {name: fired(text)[0] for name, text in failed.items()}
                refused = "definition(s) refused" in out or " refused=0" not in out or " skipped=0" not in out
                caught = catcher in failed and words in failed[catcher] and not refused
                if caught and words == "no GPU adapter":
                    # Every test on the chip, each naming the adapter: not one, and not some other failure.
                    caught = len(failed) == ON_CHIP and all("no GPU adapter" in text or "no surface on the window" in text for text in failed.values())
                why = ""
                if catcher in failed:
                    said = next((l.strip() for l in failed[catcher].splitlines() if words and words in l and "blood failure" not in l), "")
                    why = (at[catcher] or said)[:200]
                    if said and said not in why:
                        why += "\n            " + said[:200]
                others = f"  (failed in all: {len(failed)})"
            if caught:
                print(f"caught {what}\n       by {kind}: {catcher}{others}\n       why: {why}")
            else:
                survived += 1
                print(f"SURVIVED {what}\n       expected {kind}: {catcher} with `{words}`\n       it failed at: {why or 'nowhere'}\n       failed: {sorted(failed) if kind == 'test' else ''}\n" + "\n".join("       | " + l for l in out.splitlines()[-6:]))
        finally:
            open(path, "w").write(clean)
            shutil.rmtree(scratch, ignore_errors=True)
            sys.stdout.flush()
    sys.stdout.flush()
    print(f"planted={ran} caught={ran - survived} survived={survived}")
    sys.exit(1 if survived else 0)


if __name__ == "__main__": main()
